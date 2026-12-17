<!-- ETDEL © 2026 — compte rendu : coût d'un pas du serveur Pytheas sur le monde manche, mesures et allègement sans effet sur les résultats (chantier cout_pas) -->
# Coût d'un pas du serveur sur le monde `manche` (chantier `cout_pas`, 17/12/2026)

Demande de l'orchestrateur général. Constat du 16/12/2026 (`essai_14_12_contacts_cout.md`) : `Monde.avancer()` coûtait environ 2,3 ms par pas dans le chenal du Havre. L'état des portes d'écluse en prenait environ 20 %, même loin de toute écluse. Le serveur affichait 3,4 à 3,7 ms.

## Réponse
1. **Portes d'écluse : remède codé.** Dans le pas, l'état des portes ne sert qu'à trouver les faces des portes *fermées proches* du navire. Il relisait pourtant la marée aux six écluses à chaque pas, soit environ 600 µs. Il n'est plus calculé quand aucune porte visible en cabine, ouverte ou fermée, n'est à portée du navire. Gain : **environ 0,6 ms par pas**, soit −16 à −26 % selon la situation. Les résultats sont identiques au bit près (preuves plus bas).
2. **Le compteur du serveur ne chronomètre que `monde.avancer()`** (`boucle.py`). L'écart entre 2,3 ms et 3,4–3,7 ms **n'est pas reproduit aujourd'hui** : la commande du constat affiche 2,0 à 2,1 ms avant le remède. Les mécanismes qui faussent ce compteur sont mesurés (ci-dessous). La cause probable est le cœur de calcul : sur un cœur économe du processeur, le même pas coûte 1,65 fois plus. Aucun remède n'est codé, ce sont des propositions.
3. **Ce que le compteur ne montre pas** : dans le même thread physique, le rappel d'après le pas coûte environ 0,7 ms par pas en moyenne. Ce sont les mesures des capteurs : 2,3 à 3,0 ms par appel, 1,2 à 1,7 appel par publication ; avec deux navires de trafic, 1,5 à 1,9 ms par pas.

## Mesures
Méthode : `Monde.avancer()` seul, dans un seul processus, sans serveur ni réseau ; Ferry 215 m ; 50 pas d'échauffement, puis deux séries de 600 pas. Le code d'avant (`main` 041fe69) et celui d'après ont été mesurés en alternance (avant, après, après, avant), soit quatre séries par code et par situation. Une suite de tests d'une autre session tournait sur la même machine : l'alternance compense, les écarts de moins de 60 µs restent dans la dispersion.

| Situation | Avant (µs/pas) | Après (µs/pas) | Écart |
|---|---|---|---|
| Chenal, 1 km avant les musoirs, 8 nœuds (`manche_ferry_215_maquette`) | 2416 | 1795 | −621 (−26 %) |
| Terminal de Grande-Bretagne, le long des ducs-d'Albe, posé arrêté (machine restée à l'ordre du chenal : il reprend de l'erre, 0,2 m/s après 5 s) | 3644 | 3074 | −570 (−16 %) |
| Large, baie de Seine, 15 nœuds | 2427 | 1840 | −587 (−24 %) |
| Chenal, Ferry 215 m joué et deux navires de trafic (ferry sortant, chalutier) | 3740 | 3071 | −669 (−18 %) |
| À 142 m d'une porte visible (sas Quinette de Rochemont, rayon 157 m), navire **figé** au 6e pas contre un ponton (ouvrage 20000202) | 1576 | 1579 | 0 |

La dernière ligne montre qu'à portée d'une porte, le coût des portes reste le même. Le navire y est figé : ni RK4 ni mouvement, d'où un pas plus court que les autres.

### Où part le temps d'un pas (µs, deux séries de 600 pas par code, un lancement)
| Partie | Chenal avant | Chenal après | Quai avant | Quai après | Large avant | Large après | Trafic avant | Trafic après |
|---|---|---|---|---|---|---|---|---|
| Environnement local (`_calculer`), en tout | 1333 | 670 | 1637 | 1032 | 1328 | 778 | 2421 | 1809 |
| dont état des portes (`portes_effectives`) | 631 | 0 | 606 | 0 | 586 | 0 | 583 | 0 |
| dont hauteurs d'eau (marée et fonds ; à quai, hauteur des cotes seule) | 405 | 385 | 340 | 338 | 465 | 482 | 1049 | 1028 |
| dont courant aux 3 points et reste | ≈ 300 | ≈ 285 | ≈ 690 | ≈ 694 | ≈ 277 | ≈ 296 | ≈ 790 | ≈ 781 |
| Intégration RK4 (modules de forces, 5 évaluations) | 1134 | 1071 | 1861 | 1849 | 998 | 1034 | 1086 | 1056 |
| Contacts (`examiner`) | 57 | 54 | 176 | 175 | 54 | 57 | 118 | 117 |
| Trafic : avance cinématique et feux | — | — | — | — | — | — | 74 | 73 |
| Reste d'`avancer` | ≈ 32 | ≈ 31 | ≈ 33 | ≈ 33 | ≈ 30 | ≈ 32 | ≈ 45 | ≈ 44 |
| **Pas** | **2556** | **1826** | **3707** | **3089** | **2410** | **1901** | **3744** | **3099** |

- À quai, les hauteurs passent par les faces des quais : la marée y est lue deux fois par pas, pour 700 µs.
- Avec trafic, chaque navire de trafic (cinématique) coûte environ 600 µs d'environnement par pas : hauteurs et courant complets. Seuls les contacts et la publication en lisent une partie.

### Portes d'écluse : pourquoi 20 % loin de toute écluse
- `EnvironnementZone._calculer` demandait à chaque pas `portes_fermees(pas, forcées)`. Mis en cache par pas, ce calcul était fait une fois par pas pour tous les navires.
- Ce calcul passe par `MareeMonde.portes_ouvertes`, qui relit la marée libre au point de chaque écluse : 6 écluses, chacune avec bilinéaire, sommation des harmoniques et repérage dans la Seine. Il reconstruit ensuite l'index des faces des portes fermées.
- Ce résultat ne servait qu'à `proches(n, e, rayon)`, vide tant qu'aucune porte n'est à moins du rayon du navire (157 m pour le Ferry 215 m).

**Remède** (`pytheas/serveur/environnement/champs.py`) : `portes_a_portee(n, e, rayon)` interroge un index de *toutes* les portes visibles en cabine, ouvertes ou fermées. Cet index ne dépend que du monde et il est gardé dans le cache du fournisseur. Le cache est neuf quand la marée change (`fournisseur_regle`) ou quand l'heure est décalée (`a_l_heure`). L'état des portes n'est calculé que si une porte est à portée.
- **Sans effet sur les résultats** : `proches` filtre chaque face sur sa propre boîte, donc l'index des portes fermées est un sous-ensemble de celui de toutes les portes. Si aucune porte n'est à portée, aucune porte fermée ne l'est.
- Aucun état dans `self`, aucune interface ni ordre d'évaluation touché, aucune valeur changée.
- Hors du pas, l'état des portes reste calculé une fois par publication, dans le thread des journaux de session : `message_etat`, puis `portes_fermees_cabine`, pour 585 µs par appel. Avec un poste instructeur, les champs qui lui sont envoyés le calculent aussi.

### Boucle du serveur
Ce que mesure le compteur : `BouclePhysique.run` chronomètre `self.monde.avancer()`, et seulement lui. Ce n'est pas du temps processeur : c'est du temps d'horloge, mesuré dans le thread physique.

| Serveur, `manche_ferry_215_maquette`, 20 s, ports 47510 et 47511 | Avant (µs/pas affichés) | Après |
|---|---|---|
| Serveur seul, `--sans-journaux` (deux lancements) | 2136, 2094 | 1821, 1902 |
| Commande du constat, journaux actifs (deux lancements) | 2010, 2085 | 1671, 1810 |
| Même commande sur le scénario avec deux navires de trafic, journaux actifs (un lancement) | 2915 | 2562 |
| Serveur, poste instructeur et une cabine de deux fenêtres (`mesure_charge`, deux lancements) | 2075, 2090 | 1708, 1721 |
| Thread physique, temps processeur (`mesure_charge`), en % d'un cœur | 14,2 à 18,4 % (2,8 à 3,7 ms par pas) | 12,2 à 12,8 % (2,4 à 2,6 ms par pas) |

Ce qui fait différer le compteur d'une mesure isolée :
- **Cadence temps réel : environ +270 µs.** Avec 18 ms de sommeil entre deux pas, dans un seul thread, un pas coûte 2085 µs au lieu de 1820. En cause, les caches refroidis et la fréquence du processeur.
- **Mesures des capteurs avant la publication : environ −250 à −300 µs (estimé d'après le nombre d'appels, non mesuré).** Elles sont prises dans le rappel d'après le pas (`rappel_apres_pas`, `instantane_mesure`). Elles calculent l'environnement du navire au pas suivant, qu'`avancer` retrouve ensuite dans le cache, environ un pas sur trois ou quatre. Ce travail est fait hors du compteur.
- **Rappel d'après le pas, hors du compteur : environ 700 µs par pas** dans le thread physique (716 et 971 avant, 692 et 676 après). Les mesures coûtent 2,3 à 3,0 ms par appel et sont prises 1,2 à 1,7 fois par publication, car la fenêtre est de 1,5 pas (`FENETRE_MESURES`). Avec deux navires de trafic, ce rappel monte à 1,5 à 1,9 ms par pas : les mesures se prennent navire par navire et coûtent 5,8 à 6,3 ms par appel. Les journaux d'après le pas ne coûtent que 8 µs. C'est ce rappel qui fait passer le thread physique de 2,1 ms affichées à 2,8–3,7 ms réelles.
- **Partage du verrou global de Python** : la publication (0,3 à 5 ms par publication selon les postes connectés) tourne dans le thread réseau, et les journaux de session dans le leur (dont 585 µs d'état des portes par publication). Un pas qui la croise peut attendre jusqu'à l'intervalle de bascule du verrou (5 ms par défaut). Le maximum affiché en vient (4 à 7 ms) ; la moyenne en est peu touchée ici.

**Cœur de calcul : cause probable de l'écart.** Le processeur (i7-14700K) a des cœurs performants (cœurs logiques 0 à 15) et des cœurs économes (16 à 27). Mesure isolée du chenal, processus attaché à un seul cœur logique :

| Code | Cœur performant (2, 4) | Cœur économe (20, 24) | Rapport |
|---|---|---|---|
| Avant | 2385, 2380 | 3936, 3953 | 1,65 |
| Après | 1769 (cœur 2) | 2762 (cœur 20) | 1,56 |

Le rapport de 1,65 est celui du constat (3,5 / 2,1). Le thread physique ne travaille qu'environ 10 % du temps ; Windows peut alors le placer sur un cœur économe (choix du planificateur de Windows, non observé ici). Sur quel cœur tournaient les lancements du constat, on ne le sait pas : c'est une cause probable, pas établie. Le serveur retire déjà le bridage EcoQoS du processus (`soustraire_au_bridage`), mais cela ne fixe pas le cœur.

Les 3,4 à 3,7 ms du constat viennent de l'exécutable compilé (rapport du 16/12/2026) et d'un lancement de l'orchestrateur, sur une machine chargée (le rapport du 16/12 note les tests d'une autre session). Ni la commande du constat ni le serveur avec poste instructeur et cabine ne les redonnent aujourd'hui. L'exécutable n'a pas été essayé : aucune construction n'a été faite dans ce chantier.

## Preuves
- **Rejeu au bit près, avec trafic** : session de 60 s (3 000 pas) sur `manche`, Ferry 215 m joué et deux navires de trafic dans le chenal du Havre, enregistrée par le serveur avec le code d'avant.
  - Rejeu avec le code d'après : **IDENTIQUE au bit près**, 183 lignes de trace, empreintes des états comprises, code de sortie 0. L'avertissement attendu sur l'empreinte du code est affiché.
  - Rejeu avec le code d'avant : IDENTIQUE.
  - Traces fines à chaque pas (`--chaque-pas`, 9 003 lignes, trois navires) : **identiques à l'octet**, SHA-256 `37b3d2a8f1864e0b…` des deux côtés.
- **Banc KVLCC2** (`python -m pytheas.banc_essais --navire kvlcc2 --rapport`), une fois avec chaque code : rapports identiques, hors temps de calcul (266,9 et 261,4 µs par pas) et chemin du rapport.
- **Près d'une porte** (branche que le rejeu ne prend pas), test neuf `tests/environnement/test_portes_a_portee.py` :
  - marée fabriquée, trois portes, dont une biaise et une non visible ;
  - bords des boîtes élargies du rayon, à ±1 mm, et tirages autour, soit 1 672 points ; rayons de 5 et 157,25 m ;
  - toutes les portes fermées : `portes_a_portee` donne la même réponse que les portes fermées proches ;
  - sans forçage, ou avec forçage partiel : jamais une porte fermée proche sans porte à portée.
  
  Il passe, lancé en script et dans la suite. Même contrôle sur le monde `manche` : 9 portes visibles (18 faces), 4 instants, 22 896 points, 7 009 à portée, **0 écart**.
- **Suite rapide** (17/12/2026, 15 h 28, depuis le `Pytheas` du chantier ; `pytheas` importé de `chantiers\cout_pas\Pytheas\pytheas`) : `pytest -q -m "not lent" tests -p no:cacheprovider -rs` donne **2 775 passés, 1 sauté, 4 xfail, 168 désélectionnés, aucun échec**, en 10 min 16 s. Sauté : `tests/noyau/test_monde_carte_radar.py:54`, zone `essai_monde` absente, comme sur `main`.

## Non vérifié
- **L'écart de 3,4 à 3,7 ms** : non reproduit au serveur ; reproduit par le seul choix du cœur (mesure isolée). Le cœur effectivement pris par le serveur n'a pas été relevé ; l'exécutable compilé n'a pas été essayé.
- **Rejeu d'une session qui passe près d'une porte** : la branche n'est prouvée que par le test d'équivalence et par les tests existants des portes (`tests/hydro/test_portes_contact.py`, dans la suite).
- **Charge de la machine** : une suite de tests d'une autre session tournait pendant les mesures, d'où l'alternance avant/après. Les chiffres absolus peuvent varier de quelques pour cent.
- **Le rejeu compare les états**, pas les messages publiés ; le radar n'a pas été mesuré.
- **Rappel d'après le pas** : chronométré sur un lancement par code et par scénario seulement.

## Propositions non codées (à porter à ETDEL)
1. **Portes près des écluses et dans la publication** : repérer une fois pour toutes, à la construction de `MareeMonde`, les points des portes dans la Seine. Le contrat `reperes` existe déjà : mêmes valeurs au bit près. Gain estimé : environ 200 µs sur 585 par calcul de l'état des portes, à chaque publication et à chaque pas près d'une écluse. Cela ajoute un champ calculé à `MareeMonde`. Regrouper les six lectures de marée en un seul appel vectorisé gagnerait davantage, mais le bit près n'est pas garanti (sommation de `einsum` sur plusieurs points) : à vérifier avant.
2. **Navires de trafic cinématiques** : environ 600 µs d'environnement complet par navire et par pas. Ils n'en lisent que les hauteurs et les obstacles (échouage et contacts, `contacts.releves`), plus ce qu'en lit la publication. Un environnement réduit pour eux changerait ce que contient `EnvironnementLocal` : c'est un changement d'interface. Gain estimé : le courant aux trois points, environ 0,2 ms par navire de trafic (mesure du tableau, non essayé).
3. **Mesures des capteurs une seule fois par publication**, au lieu de 1,2 à 1,7 fois (`FENETRE_MESURES`) : environ −0,2 ms par pas pour un navire seul, et −0,5 ms environ avec deux navires de trafic, dans le thread physique. Dans certains cas, le pas d'où viennent les mesures publiées changerait : ce serait un effet sur ce qui est publié.
4. **Bilan du serveur** : afficher aussi le temps complet du thread physique (pas et rappels), car c'est lui qui borne l'accélération. Aujourd'hui environ 1,8 + 0,7 ms par pas, soit ×8 au plus pour un navire seul. C'est un changement d'affichage.
5. **Thread physique sur les cœurs performants** : le placer sur ces cœurs, par exemple avec `SetThreadSelectedCpuSets` ou une priorité relevée, au démarrage du thread. Gain possible : jusqu'à 1,6 fois sur le pas quand Windows choisit un cœur économe. C'est un réglage du système, sans effet sur les résultats, mais il est à décider (machines d'ETDEL, PC portable) et à mesurer sur l'exécutable.
6. Hors mandat, déjà signalé le 16/12 : à quai, faces des contacts (RK4 à 1,85 ms au terminal) ; ne comparer qu'aux côtés voisins du contour.

## Commits (`chantier/cout_pas`)
- dd035bc : remède des portes, test d'équivalence, ligne au journal des versions.
- fa53a3f et suivant : ce rapport.

## Références
Documents utilisés : `.claude/taches/journal/essai_14_12_contacts_cout.md` ; `.claude/taches/journal/pytheas_maree_cout.md` ; `docs/00_cadre.md` § 4.5 et § 4.8 ; `docs/10_physique.md` § 5.8 ; `Pytheas/pytheas/serveur/boucle.py`, `monde.py`, `reseau.py`, `flux.py`, `publication.py`, `environnement/champs.py`, `environnement/maree_monde.py`, `physique/contact.py` ; `Pytheas/pytheas/outils/mesure_charge.py`, `rejouer.py`.
Documents utiles : `docs/90_organisation.md` § 14 (chantiers) ; `Pytheas/CHANGELOG.md`, section « En cours ».
