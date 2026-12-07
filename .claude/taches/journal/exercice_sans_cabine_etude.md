<!-- ETDEL © 2026 — compte rendu : préparer un exercice sans cabine, étape 1 (étude, lecture seule) -->
# Exercice sans cabine : étude (17/11/2026)

Lu dans `main` de Pytheas et de Phileas seulement ; rien modifié, rien lancé.

## 1. Où se décide « joué » ou « trafic » aujourd'hui
Un seul critère partout : **cabine non vide = joué**. Le modèle ne décide rien : tout modèle listé au poste instructeur
est jouable (`salle.py:130-164`, `navire_joue` = sections `SECTIONS_NAVIRE_JOUE`, `[transmetteur]` comprise,
`bibliotheque.py:352, 727`).
- **Poste instructeur** (`Phileas/instructeur/instructeur.gd`) : `cabine_libre` 1247-1255 rend `""` quand toutes les
  cabines sont prises ; `ajouter_navire` 1273-1277 met alors `cabine = ""` (« Aucune cabine libre : … ajouté au
  trafic ») ; `navires_joues` 1192-1195 (liste « Général ») ; `_changer_navire` 1397-1407 : « Aucune (non joué) »
  (1728) envoie au trafic, et **le navire qui perd sa cabine passe aussi au trafic** (1402) ; trafic ajouté par sa
  page : `pnj/panneau_pnj.gd:419`.
- **Préparation** (`pytheas/serveur/salle.py`) : doc 36 ; `preparation_depuis_scenario` 254-257 (joué → sa cabine ou
  « Cabine <rang> ») ; `lire_preparation` 353-357, 380-381, 387 ; `scenario_toml` 450-452 (`joue = bool(cabine)`), 470,
  472 ; `preparation_pnj` 915 (`cabine ""`).
- **Scénario** : `bibliotheque.py:1627-1634` (`joue` obligatoire ; joué sans clé `cabine` → « Cabine <rang> » ;
  `cabine` refusée à un non joué), 1671-1676 ; `scenario/exercice.py:436` (non joué → PNJ cinématique), 717-720
  (joué : `[transmetteur]` exigé), 872.
- **Protocole** : `protocole.py:1425-1442` (`cabine` défaut `""`, route et statut sans cabine) ;
  `PROTOCOLE_RESEAU.md:515` (« `""` : navire non joué »), 600 (« un PNJ est un navire sans cabine »), 1238 (`joue` de
  la description des navires) ; miroir `Phileas/reseau/protocole.gd:2780-2782`, 3340, 3996.
- **Serveur réseau** : `reseau.py:757-760` `_attribues` (cabine non vide, sans motif : seuls ces navires sont pris
  par une fenêtre), 1486-1491, 1506-1512 `message_cabines` ; 1624-1637 (cabine supprimée → navires sans cabine).
- **Cabines** : `cabines.py:493-500` : la liste des cabines est **dispositions ∪ cabines des navires attribués**,
  `conduite` faux sans fenêtre de conduite présente ; avertissement rouge « <cabine> : aucun écran de conduite
  présent » (`configurateur/modele_cabine.gd:571-585`), affiché à droite des onglets et dans l'infobulle de Lancer
  (`instructeur.gd:906-922`).

## 2. Solution retenue : une cabine nommée d'office, sans format ni protocole nouveaux
Comparées :
- **A (retenue)** : quand aucune cabine n'est libre, le navire ajouté prend un nom de cabine neuf, « Cabine k » (premier
  k non pris). Il est joué (scénario `joue = true`, `cabine = "Cabine k"`), sa cabine apparaît d'office au
  configurateur (`cabines.py:493`) sans écran, donc en rouge : c'est l'« attente de cabine ». On l'attribue ensuite
  en y plaçant des écrans, ou en choisissant une autre cabine dans « Général ».
- **B** : `joue` séparé de `cabine` dans le message `preparation` (champ facultatif, compatible), cabine vide admise
  pour un joué dans `lire_scenario`, `salle.py` (4 endroits), `protocole.py`, `protocole.gd`, exemples,
  `_attribues`, filtres du poste instructeur, et un avertissement nouveau. Plus gros, et un navire sans cabine ne
  pourrait être pris par aucune fenêtre (`_attribues`). Écartée.

Avec A : scénarios enregistrés relus tels quels (format inchangé) ; protocole inchangé (pas de montée de version) ;
rejeu au bit près intact (exercice et journal inchangés).

Code à toucher :
1. `instructeur.gd:1247-1255` `cabine_libre` : au lieu de `return ""`, rendre `"Cabine %d" % k`, k premier entier dont
   le nom n'est pas dans `noms_cabines()`. `1276-1277` : notification remplacée par « « X » en attente de cabine
   (Cabine k) ». `1402` : `autre["cabine"] = nv["cabine"]` (échange des cabines) au lieu de `""`, sinon une attribution
   faite après coup renvoie l'autre navire au trafic.
2. `reseau.py:1763` : après `await self.diffuser_salle(...)`, `await self._diffuser_cabines()`. Vérifié : le message
   `cabines` n'est renvoyé aujourd'hui qu'à un événement d'écran ou du configurateur (`reseau.py:670, 1547, 1621`),
   jamais à un changement de préparation ; sans cette ligne, la cabine d'attente et son avertissement ne paraissent
   pas. `reseau.py:933` : envoyer aussi `cabines` à l'ouverture du poste quand `self._navires_cabines()` n'est pas
   vide (sinon un serveur sans écran ni disposition n'envoie rien).
3. `docs/50_postes.md` § 10.2 « Navires » : une phrase (navire ajouté sans cabine libre : joué, « Cabine k », en attente) ;
   retirer la remarque de l'« À faire » 0.31.0 une fois validé. `salle.py`, `scenario/`, protocole : rien.

## 3. Au lancement, un navire joué dont la cabine n'a aucune fenêtre (état du code)
- Construit comme tout joué : physique RK4 (`exercice.py:436`), barre 0, régime d'autopropulsion à sa vitesse de départ
  (`salle.py:465-466`) ; ajouté par « Général », il part stoppé (vitesse 0, `instructeur.gd:1275`) : il dérive au
  vent et au courant, sans personne à la commande. Il peut s'échouer ou aborder (figé, § 5.10).
- Le serveur refuse les ordres de conduite de l'instructeur (§ 10.2) ; celui-ci peut le **déplacer** (en pause ou non).
- La disposition des cabines est figée monde chargé (`reseau.py:1559-1561`) : on ne place plus d'écran dans sa cabine.
  Une fenêtre lancée à part (`--navire <nom>`, ou choix à l'accueil) peut le prendre : il est attribué
  (`_attribues`), et `diffuser_salle` donne leur navire aux fenêtres qui en attendaient (`reseau.py:856-871`).
- Signalé à l'instructeur avant et pendant : avertissement rouge permanent, et infobulle de Lancer ; le lancement
  n'est pas bloqué (§ 11.11).
- Non vérifié : feux (un joué n'a pas les feux automatiques des PNJ ; état au départ non relu), pilote automatique,
  AIS et NMEA d'un joué sans fenêtre.

## 4. Étapes
| # | Agent | Fichiers | Essai court |
|---|---|---|---|
| 1 | `instructeur` | `Phileas/instructeur/instructeur.gd` (1247-1255, 1276-1277, 1402) | serveur neuf, aucune cabine créée : ajouter 3 navires → 3 dans « Général » (Cabine 1, 2, 3) ; attribuer le 3ᵉ à Cabine 1 → échange, aucun au trafic ; enregistrer, recharger : `joue = true` partout |
| 2 | principal | `pytheas/serveur/reseau.py` (933, 1763) | même essai : « Cabine 2 : aucun écran de conduite présent » en rouge dès l'ajout ; poste instructeur fermé et rouvert : toujours là |
| 3 | principal | `docs/50_postes.md` | relecture |

1 et 2 ont des fichiers disjoints : en même temps ; l'essai d'ensemble après les deux, puis 3. Ni `scenarios` ni
`interface` ne sont nécessaires.

## 5. Questions pour ETDEL
1. Le navire en attente porte une cabine nommée d'office « Cabine k », qui paraît au configurateur sans écran.
   *Défaut : oui.*
2. Signal au lancement : l'avertissement rouge permanent et l'infobulle de Lancer suffisent-ils, ou une notification
   au clic sur Lancer ? *Défaut : l'existant, sans rien ajouter.*
3. Attribuer à un navire une cabine déjà prise : échange des cabines. *Défaut : échange.*
4. Supprimer une cabine au configurateur fait toujours passer ses navires au trafic (`reseau.py:1597-1604`).
   *Défaut : inchangé.*

## Références
Documents utilisés : `_SIMU/CLAUDE.md` ; `docs/00_cadre.md` § 4.2, § 4.4 ; `docs/90_organisation.md` § 14.1, § 14.2 ;
`docs/50_postes.md` § 10.1, § 10.2, § 11.8, § 11.11, « À faire » 0.31.0 ; `Pytheas/pytheas/serveur/salle.py`,
`reseau.py`, `cabines.py`, `scenario/exercice.py` ; `Pytheas/pytheas/commun/bibliotheque.py`, `protocole.py`,
`PROTOCOLE_RESEAU.md` ; `Phileas/instructeur/instructeur.gd`, `configurateur/configurateur.gd`,
`configurateur/modele_cabine.gd` ; `Phileas/reseau/protocole.gd`.
Documents utiles : `.claude/taches/exercice_sans_cabine_etude.md` (tâche) ; `pytheas/commun/exemples_protocole/`
(non relus : inchangés par la solution A).
