<!-- ETDEL © 2026 — rapport : position des antennes radar publiée dans le message navires (J20, 0.39.0) -->
# Antennes radar dans le message `navires` : rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (branche `chantier/radar`, sur 7381f39). Rien n'est commité.

## Fichiers
- `pytheas/serveur/commandes.py` : nouvelle fonction `antennes_radar(nom, donnees)`, appelée par `description_navire` juste après `tirants`. Elle utilise `antennes_du_navire` (import local, comme `air_lancement`), donc donne le même résultat que le processus radar. Fiche illisible : `print` dans la console, champ absent, aucun arrêt. Docstring du module complétée.
- `pytheas/commun/protocole.py` : champ `radars` ajouté à `_SCHEMA_DESCRIPTION_NAVIRE` (facultatif, défaut `[]`), et lecteur `_bande_radar`. Pas de nouvelle constante.
- `pytheas/commun/PROTOCOLE_RESEAU.md` : ligne `radars` dans le tableau du message `navires` (renvoi au CCRP, MSC.192(79) § 5.9), et paragraphe 0.39.0 au § 11.
- `pytheas/commun/exemples_protocole/` :
  - ajout valide : `navires_radars.json` (KVLCC2, valeurs du serveur) ;
  - refus : `invalides/navires_radar_bande_inconnue.json`, `navires_radar_sans_hauteur.json`, `navires_radars_objet.json` ;
  - les `lu` des six `navires*.json` existants ont gagné `"radars": []`. Les trames n'ont pas changé, les fins de ligne restent LF.
- Rien d'autre n'a changé : ni la vidéo, ni le calcul radar, ni la position GPS (toujours en O).

## Forme exacte du champ (pour l'agent interface)
`navires[].radars` : tableau, dans l'ordre TX A puis TX B, d'objets `{"bande": "X"|"S", "x": m, "y": m, "hauteur": m}`. Tous les champs sont obligatoires dans l'objet.
- `x` et `y` sont mesurés depuis O dans le repère navire : x vers l'avant, y vers tribord.
- `hauteur` est un nombre > 0, mesuré au-dessus de la flottaison au repos.
- Champ absent : `[]` (serveur ancien, ou fiche illisible).
- Exemple tiré du serveur, E-Flexer : `[{"bande":"X","x":76.0,"y":0.0,"hauteur":31.6},{"bande":"S","x":76.0,"y":0.0,"hauteur":28.6}]`.
- Le numéro de protocole reste 1 (ajout compatible).
- À faire dans Phileas : ajouter le champ, défaut `[]`, dans `Phileas/reseau/protocole.gd`. Sans cela, l'essai commun des trames échoue sur les `lu` des `navires*.json`.
- Correction ARPA : vitesse de l'antenne = vitesse en O + r × (x, y), puis on rapporte les mesures en O.

## Contrôles
- **Client de contrôle sur `essai_radar_trafic.toml`.** Serveur lancé avec `--radar ferry_eflexer`, TCP 47910, UDP 47911, vidéo 47912 ; il a été arrêté par son PID. Le client lit `bienvenue`, `zone`, puis `navires`. Les `radars` reçus sont égaux à `antennes_du_navire` pour les trois navires (0 écart) :
  - propre (E-Flexer) : X et S à x = 76,0 m, hauteurs 31,6 et 28,6 m ;
  - ferry (Côte d'Opale) : x = 83,1 m, 30,0 et 27,0 m ;
  - chalutier : x = 4,7 m, 11,1 et 8,1 m.
  
  Le journal du processus radar donne les mêmes valeurs pour le ferry propre (TX A 31,6 m, TX B 28,6 m, x = 76,0 m).
- **Les 16 navires de la bibliothèque** (`imprimer_navires_vues`) : tous ont reçu `radars`, aucune fiche n'est illisible, le message est valide.
- **Fiche illisible** (bande « L », silhouette non numérique) : `None`, ligne dans la console, pas d'exception.
- **Essais du protocole** (191 trames valides, 231 invalides, lues avec `lire_message` sur le code du chantier) : 0 écart.
  - avec `radars` : `navires_radars` est valide ;
  - sans `radars` : les six `navires*.json` restent valides, avec le défaut `[]` ;
  - champ mal formé (bande inconnue, hauteur absente, objet au lieu d'un tableau) : les trois sont refusés.
- **Banc d'essais** (`--essais non_regression giration zigzag`, 22 navires) : 234 mesures, 185 conformes, 2 écarts déjà consignés, **0 non conforme**.

## Questions (avec défaut)
1. Sur un vrai navire, l'antenne GNSS a sa propre position, déclarée par rapport au CCRP à l'installation. Défaut, sur décision d'ETDEL : l'antenne GNSS reste en O, donc le GPS donne déjà la position du CCRP.
2. Certaines valeurs portent un bruit de flottant, par exemple `30.799999999999997` (somme des hauteurs ESTIME). Défaut : publiées telles que calculées, pour rester identiques au processus radar. On peut arrondir au centimètre dans `antennes_du_navire` si l'interface le demande.
3. Taille du message `navires` : `radars` ajoute 110 à 140 octets par navire. La vitrine des 16 navires, qui porte toutes les livrées, fait déjà 63,6 ko, près de `TAILLE_MAX_LIGNE` (65 536). Défaut : rien de changé ; c'est une limite qui existait déjà et à surveiller quand le trafic sera nombreux. L'agent principal décidera s'il faut découper le message.
4. Pas de constante `BANDES_RADAR` : la bande est vérifiée en dur (« X » ou « S ») dans `_bande_radar`. Défaut : Phileas fait la même vérification littérale.

## Références
Documents utilisés : tâche `.claude/taches/radar_antennes_protocole.md` ; rapport `journal/phileas_radar_arpa_manoeuvres.md` ; `pytheas/serveur/capteurs/radar/antenne.py`, `processus.py` ; `pytheas/commun/PROTOCOLE_RESEAU.md`.
Documents utiles : OMI MSC.192(79), § 5.9 (point de référence commun, CCRP) ; `docs/20_instruments.md`.
