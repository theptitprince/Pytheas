# Radar : grille et repères gardés d'un exercice à l'autre (capteurs, 25/11/2026)
Copie `chantiers\radar_latence` à 11c9d65, rien commité. Python du .venv de Pytheas, `pytheas.__file__` = la copie.

**Diff.** `pytheas/serveur/capteurs/radar/processus.py` : +41 −9. `meme_monde(avant, maree_avant, zone, maree)` (nouvelle fonction pure, `try` : au moindre doute, faux). Dans `installer`, elle compare l'ancienne zone (`self._exercice.zone`) et `self._maree` aux nouvelles, avant la mise à jour ; clé `"meme_monde"` ajoutée au dict du message « exercice » (file interne, protocole réseau inchangé). `preparer_exercice(numero, donnees, ancien=None)` reprend `ancien.grille` et `ancien.reperes` si `ancien.numero == numero - 1` et `donnees.get("meme_monde") is True`. `boucle_radar` passe l'exercice précédent. Fenêtres fines non gardées. En-tête du module : une ligne.
Tests (hors git) : `tests/capteurs/test_radar_grille_cache.py` (nouveau, 2 essais) et `test_radar_file_pleine.py`, dont le lambda qui remplace `preparer_exercice` prend maintenant `*_` (1 ligne).

**Essai.** Reprise : même zone, `avec_maree` à la même hauteur, autre coefficient à même géométrie. Reconstruction : `maree_m` autre, terres relues (objet neuf), emprise autre, géométrie d'un cours d'eau ou d'un plan d'eau autre, apparition d'une marée d'un monde, exercice non consécutif, clé absente ou de type inattendu, champ absent (exception). 4 essais du radar passent.
Remarque : le tuple vide est un objet unique en Python. Deux zones dont terres, décor, ouvrages et relief sont tous vides passent donc le test par `is`. Leur grille est alors vide (None) dans les deux cas, donc la reprise reste juste. Dès qu'un de ces champs est rempli, il est comparé par identité.

**Preuve 1** (vrai `installer`, sans processus) : `meme_monde` des messages successifs.
- le_havre (fixe, fixe, fixe, `maree_m` 5,5, fixe) : [F, T, T, F, F].
- manche (coef. 95, 70, 70, fixe 4,79, coef. 95) : [F, T, T, F, F].
- Repris : 0,00 s contre 0,15 s (le_havre) et 10,3 s (manche). Grille (hauteur, classe, n0, e0, pas) et repères `np.array_equal` égaux aux reconstruits dans tous les cas.
**Preuve 2** : `calculer_lot` sur 80 instantanés (navire porteur avancé), grille reprise contre grille reconstruite, à 1,5 et 6 M. 6 553 datagrammes (7 024 816 o) identiques octet à octet, sur les deux zones et aux deux portées.
**Preuve 3** : vrai `ServeurRadar` (processus spawn) et vraie `BouclePhysique`, 20 s de régime puis `installer(exercice 2)`. Délai mesuré jusqu'au premier datagramme (avant → après) :
- manche, coefficient réglé 95 → 70 : 12,40 s → 0,74 s ; `preparer` 11,6 s → 0,03 ms.
- Sur manche, le message arrive à 0,63-0,69 s, dont 0,42-0,49 s de dépicklage ; `monde_radar` côté serveur prend 6 ms.
- le_havre, fixe : 0,24 s → 0,16 s.
- Charge du PC : 23 % (avant) et 3 % (après) sur manche ; 14 % et 3 % sur le_havre. Le gain ne dépend pas de la charge : c'est la grille qui disparaît.
**Fait 4** : au second exercice, les fenêtres fines repartent à vide. Les lots tournent sur la grille grossière (61 m sur manche), et la construction des fenêtres se fait dans le fil « radar-fenetre » (7,1 à 7,4 s mesurés). L'image reste donc vivante mais grossière pendant environ 7 s. Avant la correction, elle restait figée pendant les 11,6 s de grille, puis grossière pendant la construction des fenêtres. Bilan : 0 instantané sauté pendant les constructions.
**Preuve 5** : suite rapide 2 444 passés, 76 ignorés, 179 désélectionnés, 3 xfail, en 207 s.

**Non vérifié** :
- Aucun essai par le poste instructeur ni avec Phileas (installer appelé directement).
- Reste au second exercice sur manche environ 0,7 s : picklage et dépicklage du dict `monde`. On ne l'allégerait qu'en changeant la forme du message.
- `docs/20_instruments.md` § 6.3 n'est pas mis à jour (hors périmètre fichier de la tâche) : à l'agent principal s'il le veut.
- Scripts de mesure hors git : `scratchpad\radar_grille_cache\reprise.py` et `preuve.py`.

Références : `pytheas/serveur/capteurs/radar/processus.py`, `grille.py` ; `pytheas/commun/zone.py` (`charger_zone`, `avec_maree`) ; `pytheas/serveur/environnement/maree_monde.py` ; `pytheas/serveur/salle.py` ; `journal/radar_grille_cache_etude.md` ; tâche `radar_grille_cache.md` ; `CLAUDE.md` (règles 5 et 7) ; `docs/20_instruments.md` § 6.3.
