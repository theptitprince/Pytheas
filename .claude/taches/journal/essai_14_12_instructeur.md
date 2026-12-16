<!-- ETDEL © 2026 — compte rendu : poste instructeur à la séance d'essai du 14/12/2026 (carte, pose d'un navire, marée, zones), diagnostic puis corrections -->
# Poste instructeur à la séance d'essai du 14/12/2026 : diagnostic

**Les corrections faites ensuite sont à la fin du document.** Diagnostic en lecture seule. Matière : les 7 sessions `2026-12-14_*_preparation` du dossier d'essai et les journaux Godot du poste instructeur du même jour. Lignes de code : `main` 88677af.

## Réponse courte
| Retour d'ETDEL | Cause | Remède proposé |
|---|---|---|
| 1. Carte lente | Le poste s'ouvre sur `essai`. Choisir `manche` coûte **environ 24 s** : 15 s de serveur (44 cellules S-57 décodées deux fois, réseau figé pendant ce temps), puis 8 s de poste (44 fichiers, 188 Mo) | Ouvrir sur `manche`, chargée au démarrage ; ne plus relire les cellules à chaque démarrage ; préparer la carte en tâche de fond |
| 2. Pose lente et difficile | **Chaque geste coûte 1,5 à 1,9 s**, dont 0,7 s d'écran figé, et les gestes s'empilent. **Des réglages se perdent** : 20 clics de cap n'en donnent que 8 | Une ligne au poste supprime le gel ; n'envoyer que le dernier état ; ne pas écraser la saisie en cours |
| 3. Marée impossible à varier | La commande **existe et marche**, avant et pendant l'exercice ; aucun refus dans les journaux. **Ce qu'ETDEL a vécu n'est pas établi.** Le plus probable : il n'a rien vu varier, car ni l'heure de début ni l'heure d'éclairage ne changent la marée | Lier la marée réglée à l'heure UTC, montrer l'effet du réglage ; remonter le bloc ; lui demander ce qu'il a essayé |
| 4. Autres zones que `manche` | La liste est celle des dossiers de `monde\`, sans filtre | Masquer les zones fictives au poste, purger les anciennes à la construction |

## Chronologie rétablie
Les journaux du poste ne sont pas horodatés ligne à ligne, mais leur rotation date chaque ouverture.

| Ouverture du poste | Ce qui s'y passe |
|---|---|
| 16:46:21 à 16:58 | Choix de `manche`, puis scénario `test` et zone `le_havre` refusés ; 2 navires ; 37 envois de réglages ; arrêt du serveur. **Aucun exercice lancé, donc aucun dossier de session** |
| 16:58:42 à 20:09 | Les 7 sessions |
| 20:10:03 | Fermé en moins de 7 s |
| 20:10:10 à 20:20 | Préparation du porte-conteneurs, marée réglée, scénario `12345` enregistré |

**Correction :** 17:00, 17:05, 17:13, 17:14 et 17:18 ne sont pas des relances du serveur. Ce sont les lancements d'exercice 1 à 5 d'un même serveur (`lancement` de `session.json`, même dossier temporaire). La relance dont parle ETDEL est très probablement celle de 16:58.

## 1. Carte lente à se charger
### Mesures
Serveur et poste du dépôt sur cet ordinateur, poste à 1600 × 900, rendu Compatibilité (comme dans ses journaux).

| Étape après le choix de `manche` | Durée |
|---|---|
| Serveur : premier chargement de la zone | 14,5 à 15 s (18 s au premier essai) |
| Trou dans les états reçus pendant ce temps | 14,5 à 15 s : **le serveur ne répond plus** |
| Poste : 44 cellules lues et dessinées | 8,1 à 9,8 s |
| Pire image figée | 0,54 s |
| **Total** | **environ 24 s** |
| Redessin ensuite, du 1:2 100 000 au 1:10 000 au Havre | 17 à 135 ms : correct |

Journaux d'ETDEL : les 44 cellules ont été chargées à trois ouvertures. Leurs durées n'y sont pas.

### Cause
- **Serveur.** La zone n'est gardée qu'en mémoire : le coût revient à chaque démarrage. La lecture des cellules S-57 fait 94 % du temps. Les 44 cellules sont décodées deux fois, pour le bâti du radar puis pour les quais (`Pytheas/pytheas/commun/zone.py:773` et `:774`), alors que les rendus de carte, eux, sont gardés sur disque.
- **Réseau figé.** Ce chargement se fait dans `lire_preparation`, appelée dans la boucle réseau (`Pytheas/pytheas/serveur/reseau.py:1745`), avant le passage en tâche séparée (`:1749`).
- **Aucune attente affichée** : l'ancienne carte reste à l'écran.
- **Poste.** Tout est chargé, sans tri par emprise ni par échelle : 188 Mo de JSON (de 17 Ko à 13,6 Mo par cellule), 10 432 surfaces, 11 502 lignes, 3 531 points, 3 733 sondes, **1,1 Go de mémoire**. Un fichier par image, sur le fil d'affichage (`Phileas/reseau/client_pytheas.gd:870`).
- Sur 7,1 s mesurées sans affichage : préparation 4,2 s, JSON 1,4 s, SHA-256 0,8 s, lecture 0,3 s (`Phileas/socle/carte_s57/carte_s57.gd:529`).
- **Ordre alphabétique** : les cellules de port (`XX5…`, Le Havre et Port 2000) arrivent en dernier.

### Remèdes
| | Remède | Effet pour ETDEL | Ampleur |
|---|---|---|---|
| A | Ouvrir sur `manche` (voir point 4), chargée au démarrage | plus de zone à choisir ; l'attente passe avant l'ouverture | petite |
| B | Garder sur disque le bâti du radar et les quais, comme les rendus | 15 s ramenées à quelques secondes (estimation) | moyenne |
| C | À défaut de B, décoder chaque cellule une seule fois | 15 s ramenées à 8 s environ (estimation) | petite |
| D | Chargement de la zone hors de la boucle réseau, « Chargement de la zone… » à l'écran | le poste ne paraît plus mort | petite |
| E | Cellules préparées en tâche de fond, petites échelles d'abord, ports à la demande | carte d'ensemble presque aussitôt, moins de mémoire | moyenne |

Proposition : A, B et D, puis E.

## 2. Poser un navire
### Ce qu'ETDEL a fait
- **Première ouverture.** Il ajoute des navires, en retire, pose un porte-conteneurs de trafic vers 49,50 N 0,03 E. Suivent **37 envois de la préparation** sans un seul déplacement à la souris, donc des réglages de cap, vitesse ou cabine. Il demande deux fois le retrait du même navire, puis arrête le serveur. Le journal s'arrête **sans l'accusé du serveur**, présent à l'arrêt de 20:20.
- **Deuxième ouverture.** Le glissé marche : 3 déplacements de l'E-Flexer avant le premier lancement, 2 avant le quatrième.
- **Refus « exercice déjà en cours »** (17:05:52, 18:56:09, 19:27:56) : sans gravité. Le bouton « Lancer » reste actif pendant la construction des navires ; un second clic attend son tour et est refusé.
- **Refus du KVLCC2** (18:50:33) : juste, 16,5 m d'eau pour 20,8 m de tirant d'eau.

### Chemin d'un geste, mesuré
1. Le poste envoie **toute** la préparation (`Phileas/instructeur/instructeur.gd:1269`).
2. Le serveur reconstruit tout l'aperçu : **0,7 s**, presque entièrement la marée et les quais de la zone, qui n'ont pas changé (`Pytheas/pytheas/serveur/environnement/champs.py:213`).
3. Il renvoie à tous les postes la description de la zone, inchangée elle aussi (`reseau.py:1812` et `:867`).
4. La carte marine refait alors les aplats de ses 44 cellules (`carte_s57.gd:390`) : **écran figé 0,68 s**.
5. La préparation reçue remplace celle du poste (`instructeur.gd:1176`), même si ETDEL a cliqué entre-temps.

| Geste | Mesure |
|---|---|
| Ajouter un navire | 1,8 s |
| Déposer un navire | 1,5 à 1,9 s |
| Déposer à terre (refusé, navire ramené) | 4,0 s |
| 20 clics de +1° espacés de 0,25 s | dernier effet après **21 s** ; cap affiché **8° au lieu de 20°** |
| Lancer l'E-Flexer | 2,4 s stoppé ; construction seule à 15 nœuds : 5,5 s |

Le « difficile » vient du point 5 : l'affichage revient en arrière et le clic suivant part d'une valeur périmée. De plus, un navire ajouté arrive toujours au centre de la carte, donc au milieu de la Manche tant qu'on n'a pas zoomé.

### Pourquoi la relance a débloqué
**Vraisemblable, pas prouvé.** 37 envois valent environ 40 s de file d'attente, pendant laquelle le poste se fige et les nouveaux ordres attendent. Les deux retraits répétés et l'arrêt sans accusé vont dans ce sens. La relance vide la file. Aucun journal du serveur n'existe pour ce moment.

### Remèdes
| | Remède | Effet pour ETDEL | Ampleur |
|---|---|---|---|
| A | Ne refaire les aplats que si la zone change vraiment | plus d'écran figé à chaque geste | une ligne, carte commune avec l'ECDIS |
| B | Garder la marée et les quais d'un aperçu à l'autre tant que zone, date et marée ne changent pas | environ 0,7 s de moins par geste | petite à moyenne |
| C | Un seul envoi en attente, le dernier ; ne pas écraser la saisie en cours | plus de file, plus de clic perdu | moyenne |
| D | Ne pas renvoyer une zone inchangée | réseau et cabines allégés | petite |
| E | « Lancer » grisé avec « Lancement… » dès le clic | plus de refus « déjà en cours » | petite |

Proposition : A, B et C ensemble ; D et E dans la foulée.

**Choix d'ETDEL** : « Ajouter » pose-t-il toujours au centre de la carte, ou faut-il cliquer le point de pose, comme pour le trafic ?

## 3. Marée
### Faits
- **Aucun ordre de marée dans les 7 sessions**, ni dans le journal du poste qui les couvre. Tous ces exercices ont tourné au coefficient 95 par défaut.
- **Un seul réglage envoyé**, après 20:10, en préparation : coefficient 120, Le Havre-Antifer. Il a été accepté, puisque `12345.toml` le contient. Aucun exercice n'a été lancé ensuite.
- Juste avant, il a changé une vingtaine de fois l'**heure d'éclairage**. Il l'avait déjà beaucoup déplacée dans la session de 17:18.
- Vers 19:27, il a trouvé les portes d'écluse, situées sous le bloc de la marée dans la même page.

### État de la commande
Elle existe au protocole (`environnement`, objet `maree`), au serveur (`reseau.py:1126`) et au poste (`Phileas/instructeur/environnement/panneau_environnement.gd:518`). Essayée sur `manche` : acceptée en 0,4 s en préparation (coefficient 50) et 0,6 s en exercice (110), coefficient publié à jour. Saisie du coefficient au clavier et à la souris, en préparation : elle marche aussi.

### Ce qui peut la faire croire impossible
Trois lectures, toutes constatées dans le logiciel. Les journaux ne tranchent pas. La première leur va le mieux : ETDEL avait trouvé le bloc, et son réglage a été accepté.
1. **Rien ne varie sous ses yeux.** La pleine mer est comptée depuis le début de l'exercice (`Pytheas/pytheas/serveur/environnement/maree_monde.py:251`). Début à 10 h, 13 h, 16 h ou dix jours plus tard : même niveau au Havre (valeurs brutes du module : 1,22 m au départ, 5,17 m à 3 h, 7,92 m à 6 h). L'heure d'éclairage ne change que la lumière. Son seul réglage a été fait en préparation : seuls la courbe et les chiffres du panneau bougent. Changer ensuite l'heure de début déplace la PM réglée (document 50, question 21).
2. **Mal placée.** Il y a deux « Environnement » : le volet de gauche (vent, courant, visibilité, heures), sans marée, et le troisième onglet de droite. Dans celui-ci, à 1600 × 900, la courbe se voit mais les champs sont sous le bas de l'écran. Cela peut expliquer l'absence d'ordre pendant les 7 sessions.
3. **Bouton grisé.** On tape « 50 » : « Appliquer » reste grisé tant que le chiffre n'est pas validé (Entrée ou clic ailleurs) (`panneau_environnement.gd:581` et `:608`). Un clic sur le bouton grisé marche pourtant.

### Remèdes
| | Remède | Effet pour ETDEL | Ampleur |
|---|---|---|---|
| A | PM réglée gardée à son heure UTC quand l'heure de début change | changer l'heure de début fait monter ou descendre l'eau | petite à moyenne |
| B | Après « Appliquer », écrire le niveau obtenu au navire, avant et après | l'effet du réglage se voit tout de suite | petite |
| C | Coefficient, port et heure de PM dans le volet de gauche, avec le vent et le courant | tout l'environnement au même endroit | petite |
| D | « Appliquer » actif dès la frappe | plus de bouton mort | petite |
| E | Marée tirée de la date, réglage forcé en option | comme l'annuaire | grande ; source à confirmer |

Proposition : A et B d'abord, C et D pour le confort.

**À demander à ETDEL** : qu'a-t-il essayé, et qu'attendait-il de voir bouger ?

**Choix d'ETDEL** : la marée doit-elle suivre la date (E, question 22 du document 50) ou rester un réglage ?

## 4. Zones autres que `manche`
### Faits et cause
- La liste vient du serveur : tout dossier de `monde\` qui contient `zone.toml` ou `monde.json` (`Pytheas/pytheas/commun/bibliotheque.py:453`, `Pytheas/pytheas/serveur/salle.py:163`). Le poste l'affiche telle quelle.
- `essai` est en plus la **zone préférée** : un serveur lancé sans scénario s'ouvre dessus (`salle.py:88` et `:296`). D'où le choix de `manche` à refaire à chaque démarrage.
- `construire.ps1:450` à `:455` copie toutes les zones du dépôt, `essai` comprise, et garde exprès celles du dossier d'essai que le dépôt n'a plus.
- **Effet réel le 14/12** : `le_havre` n'est plus lisible (`tuiles\index.json` incomplet). Son scénario `test`, posé sur cette zone, a été refusé, puis la zone elle-même.

### État au 16/12
`le_havre` et `port_2000` étaient dans `_SIMU_ESSAI\Pytheas\monde` au début de ce diagnostic. Ils n'y sont plus ; le dossier porte la date du **16/12/2026 à 13:38:14**. Aucune commande de ce diagnostic n'y a écrit. Elles ont été retirées par l'orchestrateur, sur décision d'ETDEL du 16/12/2026.

### Remèdes
| | Remède | Effet pour ETDEL | Ampleur |
|---|---|---|---|
| A | `manche` zone préférée | le poste s'ouvre sur la Manche | une ligne |
| B | Zones fictives (`synthetique = true` dans `zone.toml`) absentes de la liste du poste | `essai` n'apparaît plus ; le banc, qui la charge par son nom, n'est pas touché | petite |
| C | Purge à la construction des zones absentes du dépôt | plus de zone périmée | petite |

- **Précaution pour B** : la même liste sert à accepter une préparation (`reseau.py:1745`). Il faut séparer les deux, sinon les scénarios `essai_*` deviennent impossibles à modifier.
- Ne pas livrer `essai` du tout priverait le banc de `Pytheas.exe` : écarté.

Proposition : A, B et C.

**Choix d'ETDEL** :
1. C efface aussi une zone qu'il aurait posée lui-même. Une liste des seuls noms retirés (`le_havre`, `port_2000`) l'évite.
2. Six scénarios `essai_*` sont aussi livrés dans la liste de chargement : les masquer avec la zone ?
3. Son scénario `test` n'a plus de zone : à refaire sur `manche` ou à supprimer.

## Prouvé et non prouvé
**Prouvé** (code et mesure) : les durées ci-dessus sur le dépôt, le gel de 0,68 s et sa ligne, les clics perdus, la commande de marée qui marche, la marée indépendante de l'heure de début, l'origine de la liste des zones.

**Non prouvé :**
- Les remèdes : aucun n'a été essayé, pas même celui d'une ligne contre le gel. La cause est mesurée, pas la correction.
- Les durées dans la version compilée : non lancée ; même code (`c84fc6d`), mais le temps de décodage peut différer.
- Les durées vécues par ETDEL : ses journaux du poste n'ont pas d'heure par ligne.
- La raison exacte du blocage avant la relance de 16:58.
- Ce qu'ETDEL a essayé pour la marée : à lui demander.
- L'effet de plusieurs cabines connectées sur ces durées.

Le retard de 735 s à ×5 est traité par le diagnostic voisin : pas un gel, le serveur n'a tenu que ×3,6.

## Traces laissées
- Sessions d'essai et captures au dossier temporaire de la session ; rien écrit dans `_SIMU_ESSAI`.
- **Perte** : mes lancements de Godot ont fait tourner les journaux du projet Phileas. Quatre journaux de fenêtres de cabine du 14/12 (20:13:04 à 20:13:37, 5 Ko en tout) ont été effacés sans avoir été lus. Celui de la dernière fenêtre (20:20) et tous ceux du poste instructeur sont intacts.
- Les journaux du poste instructeur des ouvertures de 16:46, 16:58 et 20:10:03 sont copiés dans les notes partagées, `journaux_poste_14_12`. Celui de la dernière ouverture (20:10:10) reste à sa place.

# Corrections (chantier/instructeur_essai, 16/12/2026)

Le mandat a été complété par ETDEL le 16/12/2026 (marée, lune, zones, nom des navires) ; ce qui suit décrit l'état final. Lignes de code : branche `chantier/instructeur_essai`. Les lignes citées dans le diagnostic ci-dessus sont celles de `main` 88677af.

## Mesures avant et après
Même ordinateur, même script, poste réel piloté à 1600 × 900, rendu Compatibilité.

| Mesure | Avant | Après |
|---|---|---|
| Choix de `manche` depuis `essai`, jusqu'à la carte complète | 23,6 s | **9,7 s** |
| dont serveur (premier chargement de la zone) | 15,4 s | 8,0 s |
| dont poste (44 cellules lues et dessinées) | 8,2 s | 1,7 s |
| Serveur muet pendant le chargement | 14,5 s | 0,23 s |
| Pire image figée pendant le chargement | 0,54 s | 0,15 s |
| Parcours par défaut : du poste connecté à la carte lue | zone à choisir | **0,4 s** (le serveur charge la zone avant, 8,9 s) |
| Déposer un navire | 1,5 à 1,9 s, dont 0,7 s figé | **0,13 à 0,15 s**, image au plus 39 ms |
| Déposer à terre (refus et retour) | 4,0 s | 0,3 à 0,5 s |
| 20 clics de cap espacés de 0,25 s | 8 gardés, 21 s | **20 gardés**, au fil des clics |
| Premier navire ajouté | 1,8 s | 0,6 à 0,9 s |
| Lancer l'E-Flexer stoppé | 2,4 s | 1,0 à 1,1 s |

## (a) Carte
- **Décodage S-57** (`Pytheas/pytheas/outils/iso8211.py:65` et `:190`) : un champ entièrement binaire est lu d'un bloc. Les 44 cellules relues sont identiques à celles de `main` (même empreinte), en 2,0 s au lieu de 5,6 s. Les rendus de carte livrés restent valables.
- **Réseau** (`Pytheas/pytheas/serveur/reseau.py:1744`) : la préparation se lit hors de la boucle réseau.
- **Poste** (`Phileas/reseau/client_pytheas.gd:1173`, `Phileas/socle/carte_s57/carte_s57.gd:535`) : lecture, contrôle et préparation des cellules en tâches de fond. L'ECDIS en profite aussi.
- **Départ sur `manche`** (`Pytheas/pytheas/serveur/salle.py:89`).
- Reste : les 44 cellules sont toujours décodées deux fois. Le corriger passe par `commun/zone.py`, réservé à la session des contacts ; gain attendu, environ 2 s.

## (b) Pose d'un navire
- **Aperçu** (`Pytheas/pytheas/serveur/environnement/champs.py:201` et `:208`) : obstacles et marée gardés tant que la zone, le début et les réglages de marée ne changent pas. 0,72 s devient 0,02 s.
- **Écran figé** (`carte_s57.gd:392`) : la même zone redécrite par le serveur ne refait plus la carte.
- **Réglages perdus** (`Phileas/instructeur/instructeur.gd:1177`) : la copie du poste n'est remplacée qu'à la réponse du dernier envoi.
- **« Exercice déjà en cours »** (`instructeur.gd:1739`) : un seul lancement à la fois ; bouton grisé, « Lancement… », préparation figée jusqu'à la réponse.
- **« Placer »** (`instructeur.gd:1354` et `:1361`) remplace « Ajouter » : on clique le point de pose sur la carte, Échap annule, comme pour le trafic.
- **Relance du serveur** : la file d'environ 40 s ne peut plus se former, un envoi étant traité en 0,1 s. La cause exacte du 14/12 reste non prouvée.

## (c) Marée, horloge et lune (décisions d'ETDEL du 16/12/2026)
**Une seule horloge.**
- L'heure de l'exercice fait le jour, la nuit, la marée, la lune et l'heure UTC du GPS. Elle se règle au même endroit avant et pendant l'exercice (`instructeur.gd:1826`).
- **Retiré du poste** : la section « Heure d'éclairage », la date de début à part, le fondu et le bouton « = Exercice ».
- Au serveur, le changement d'heure existant est pris au début du pas et journalisé (`Pytheas/pytheas/serveur/monde.py:956` et `:426`). En pause, la marée publiée le suit aussitôt.

**Deux réglages de marée** : le coefficient et l'instant d'une pleine mer, date et heure, au Havre (`panneau_environnement.gd:662`). Le choix du port est retiré.
- La pleine mer tombe à la minute fixée à tout coefficient de 20 à 120 : seule l'origine des temps est recalée (`Pytheas/pytheas/serveur/environnement/maree_monde.py:267`). Le modèle de marée ne change pas.
- Le poste montre la hauteur au Havre, « montante » ou « descendante », les pleines mers voisines que couvre la courbe (6 h avant) et l'effet du dernier réglage (`panneau_environnement.gd:645`).
- **Par défaut** : pleine mer au Havre à l'heure de début (`salle.py:329`).
- **Scénarios antérieurs** : `maree_pm_h`, ou rien, devient début + `maree_pm_h` au même port (`maree_monde.py:330`) : même marée à 10 µs près. Lancé directement, l'ancien scénario est lu comme avant.

**Essai au vrai poste** (coefficient 70, PM fixée au 22/06 à 03:30) :

| Geste | Heure | Hauteur au Havre |
|---|---|---|
| Préparation | 21/06 12:00 | 4,57 m, montante |
| À chaud | 23/06 04:00 | 7,24 m, montante (PM à 04:20) |
| À chaud, +1 h | 23/06 05:00 | 7,18 m, descendante |
| En pause, +1 h | 23/06 06:00 | 6,78 m, descendante |

**Rejeu** : une session jouée par le réseau, heure puis marée changées à chaud, se rejoue au bit près (`tests/serveur/test_heure_a_chaud.py`). Une session antérieure garde son comportement : son changement d'éclairage reste sans effet sur la marée.

**Lune calée sur la marée** (`Pytheas/pytheas/commun/lune.py:124`).
- Elle passe au méridien du Havre 9 h 25 avant la pleine mer fixée (`lune.py:40`). `# ESTIME` : aucune valeur citable trouvée pour Le Havre. Méthode : éphéméride du projet aux deux journées Copernicus des scénarios de marée, 9,24 h en vive-eau, 9,60 h en morte-eau.
- Elle est sur l'écliptique (écart au réel de 5° environ au plus), au jour lunaire ; phase d'après le coefficient.
- **Ajout à la règle reçue** (`lune.py:114`) : deux pleines mers successives donnaient deux ciels opposés pour la même marée. Le passage supérieur est désormais celui des deux qui s'accorde le mieux avec la phase.
- **Désaccord restant**, 90° au plus, pour une PM au Havre (UTC) : pleine lune au plus faux vers 3 h 30 ou 16 h, juste vers 9 h 30 ou 22 h ; premier quartier, l'inverse.

**Protocole, un changement** : `environnement.maree` porte `coefficient` et `pm` ; `port` et `pm_h` sont retirés. `champs` gagne `pm`, et `champs.ports`, jusqu'ici vide, porte le port de référence. Trames d'exemple à jour.

## (d) Zones (rectifié par ETDEL le 16/12/2026)
- Aucun filtre : `essai` reste proposée et livrée. Masquage et purge retirés, `construire.ps1` inchangé.
- **Confirmé** : la liste se tire des dossiers de `monde\` (`bibliotheque.py`, `lister_zones` ; `salle.py:164`). Elle se met à jour **à chaud** : le serveur regarde les dossiers toutes les 2 s et prévient le poste (`reseau.py:1874` à `:1888`). Essayé serveur ouvert : dossier supprimé, liste à jour 1,6 s après.
- Le serveur s'ouvre sur `manche` au lieu de `essai` (`salle.py:89`) : c'est ce qui évite l'attente du point (a).

## (e) Nom des navires, émis à l'AIS (ETDEL, 16/12/2026)
- Champ « Nom (AIS) », facultatif, vingt caractères : navire joué, navire de trafic, et à la pose du trafic (`instructeur.gd:1630` et `:1642`). Modifiable en préparation seulement.
- Gardé dans la préparation et le scénario (`[[navires]] nom_ais`). Un scénario sans ce champ se charge et s'écrit comme avant.
- **`flux.py` : aucune ligne changée.** Le nom remplace celui du modèle au chargement du navire (`Pytheas/pytheas/serveur/scenario/exercice.py:736`), là où l'AIS, les instruments et la coque le lisent déjà. Il passe donc avant tout nom par défaut du tri des navires.
- **À l'AIS** : majuscules, accents retirés, « œ » devient « OE », coupure à vingt caractères, espace pour un caractère hors de la table.
- **Doublons** : signalés en tête du panneau, sur toutes ses pages, jamais interdits (`instructeur.gd:1652`). Deux navires du même modèle sans nom sont donc signalés aussi.
- Constat reçu vérifié : renommer une cabine ne change rien à l'AIS.

## Contrôles
- **Suite de tests hors essais lents** : 2743 passés, 1 sauté (zone `essai_monde` absente de la copie), 4 xfail déjà marqués, 0 échec, 182 essais lents non pris.
- **Après la dernière retouche de la lune**, `tests/environnement` et `tests/serveur` en entier, essais lents, sessions et rejeux compris : 423 passés.
- Essais neufs : `test_instructeur_essai.py`, `test_horloge_maree.py`, `test_heure_a_chaud.py`, `test_nom_ais.py`.
- Poste, hors écran : `verifier_preparation_poste.gd` (23 contrôles) et ses voisins passés ; 211 trames d'exemple relues à l'identique, 249 refusées.
- ECDIS : 12 ouvertures sur `manche`, dont 6 fermées entre 1,2 et 4 s, sans erreur.

## Non vérifié
- Version compilée, plusieurs cabines connectées, poste instructeur sur un autre PC que le serveur.
- Le nom AIS sur l'écran d'un ECDIS ou d'un radar : la trame émise est relue par un décodeur, pas à l'écran.
- La lune dans la vue 3D : place et phase sont contrôlées par calcul, pas à l'œil.
- Les essais lents de l'hydrodynamique, de la propulsion, des navires et du banc.
- **Une fermeture inexpliquée** : au premier essai de l'ECDIS, la fenêtre a perdu la connexion au bout de 8 s. Les tâches de fond ont ensuite été réécrites ; les 12 ouvertures suivantes sont propres. Lien non établi.

## Questions ouvertes pour ETDEL (défaut retenu)
1. Pleine mer d'une préparation neuve ? Défaut : au Havre, à l'heure de début (document 50, question 22).
2. Lune : la phase peut contredire sa place, de 90° au plus. Défaut : place par la marée, phase par le coefficient (question 13).
3. Pose d'un navire joué au point cliqué, ou au centre de la carte ? Défaut : au point cliqué (question 23).
4. Nom d'un navire changé en cours d'exercice ? Défaut : non (question 24).
5. Son scénario `test`, posé sur `le_havre`, ne se charge plus. Défaut : laissé tel quel.

Consignes écrites : `docs/50_postes.md` § 10.2, § 11.2 et questions 13, 21 à 24 ; `docs/00_cadre.md` § 4.4 ; renvois dans `docs/10_physique.md` et `docs/30_monde.md`. Reste à l'orchestrateur : `CHANGELOG.md`.

## État pour une reprise (16/12/2026, 16 h 20)
- **Fait et prouvé** : les points (a) à (e), tout est commité sur `chantier/instructeur_essai`. Rien en cours, aucun processus laissé.
- **Suite** : relecture et fusion par l'orchestrateur, puis construction et essai de la version compilée.
- **À accorder à la fusion** : `champs.py` garde les obstacles en mémoire par zone (session des contacts) ; `lune.py` et `publication.py` (session du ciel) ; noms par défaut des fiches (session du tri des navires).
- **Commande pour reprendre**, depuis `Pytheas` du chantier : `.venv\Scripts\python.exe -m pytest tests -m "not lent" -q -rsx` (10 min).

## Références
Documents utilisés :
- `docs/50_postes.md`, § 10.2 et questions ouvertes 19, 21 et 22.
- Code Pytheas : `commun/zone.py`, `commun/bibliotheque.py`, `serveur/salle.py`, `serveur/reseau.py`, `serveur/publication_champs.py`, `serveur/environnement/champs.py` et `maree_monde.py`, `outils/rendu_s57.py`, `installation/construire.ps1`.
- Code Phileas : `instructeur/instructeur.gd`, `instructeur/prise_navire.gd`, `instructeur/environnement/panneau_environnement.gd`, `socle/carte_s57/carte_s57.gd`, `reseau/client_pytheas.gd`, `reseau/paquet_zone.gd`.
- Données : monde `manche` 618882b42f09 ; sessions, `scenarios\12345.toml` et `scenarios\test.toml` du dossier d'essai ; journaux Godot du poste instructeur du 14/12/2026.
- Contrôles : `Pytheas/tests/serveur/test_instructeur_essai.py`, `Phileas/outils/verifier_preparation_poste.gd`, code `Pytheas/pytheas/outils/iso8211.py`, `commun/lune.py`, `commun/nmea.py`, `serveur/monde.py`.
- Journées Copernicus des scénarios de marée : `Pytheas/monde/manche/maree/VE.json` (NWSHELF_ANALYSISFORECAST_PHY_004_013) ; décalages des ports : `ports.json`.
- Note `essai_14_12_contacts.md` (diagnostic voisin).

Documents utiles :
- Journaux `pytheas_maree_reglage.md` et `etude_references_maree.md`.
- `Pytheas/installation/NOTICE_ZONES_NAVIRES.md`.
