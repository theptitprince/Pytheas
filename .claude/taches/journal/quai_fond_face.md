<!-- ETDEL © 2026 — rapport : fond lu au pied des faces de quai (B, ETDEL 27/11/2026) -->
# Fond lu au pied des faces de quai (B) : rapport

**Réponse** : B est codé dans `EnvironnementZone._calculer`. Les tests de la copie sont verts. Avant le correctif, le trafic et le navire joué se figeaient « fond de 0.0 m » à la première dent. Avec B, ils longent le quai sans se figer, sur Port 2000, Le Havre et `manche`. Rien n'est commité.

## Fichiers
- `pytheas/serveur/environnement/champs.py` (copie `chantiers\quai_fond`, branche `chantier/quai_fond`), +56 / −1 :
  - en-tête, point 8 (l. 37-38) ;
  - import de `OUVRAGE` (l. 62) ;
  - `pas_au_point` et `hauteurs_pied_des_quais`, fonctions pures (l. 136-180) ;
  - `_calculer` : obstacles de la zone lus avant les hauteurs (l. 410), puis correction des 5 points de carène, avant l'enfoncement en eau douce (l. 421-427).
- **Règle** :
  - elle ne joue que si `zone.cote_terre` existe (zone du monde) et ne s'applique qu'aux faces `OUVRAGE` de l'index de la zone ; dans une zone du monde, ce sont uniquement les traits de `_quais_monde` ;
  - les faces des portes d'écluse sont ajoutées plus tard, depuis un autre index : elles ne comptent pas ;
  - un point est corrigé s'il est lu à terre (cote < `cote_terre`, même critère que `Zone.a_terre`) et à moins d'un pas d'une face (`< pas`), au droit du segment (0 ≤ f ≤ 1), d'un côté ou de l'autre ;
  - le pas est celui du niveau le plus fin qui répond au point (`BathymetrieNiveaux._repond`), sinon `BathymetrieGrille.pas` ;
  - le point corrigé prend la hauteur `hauteurs_points` (même marée, même centre) lue à un pas devant la face, si ce point-là lit de l'eau ; on garde la plus profonde de la valeur brute et des faces retenues ;
  - le profil de berge n'est pas touché.
- **Bit près** : aucun point à terre, ou aucune face proche, donne le même tableau, sans autre opération (le seul coût est un `cotes` sur 5 points près d'un quai). La zone d'essai et l'eau profonde ne sont pas concernées (`cote_terre` None).

## Tests (fichiers non suivis de la copie)
- `tests\environnement\test_pied_des_quais.py`, 8 tests sur une grille fabriquée (pas 5 m, cote de terre −7,94 m, face en e = 0, dent à 0,47 m devant) :
  - dent, flanc sur la face et flanc 3 m derrière : 0 → 12 m ;
  - témoin à 6 m derrière : reste à 0 ;
  - bouts de face (n = 55 et n = −5) : rien ;
  - angle de darse : corrigé à n = 48, où le point devant lit de l'eau ; non corrigé à n = 49,9, où le point devant chaque face est à terre ;
  - **grille déjà en eau au pied de la face (C)** : sur la face, devant elle et 1 m derrière, même objet rendu, sans double correction ;
  - dans la bande derrière la face où la grille C lirait encore la terre à moins d'un pas (e = −4,8 m), B relève toujours le point au pied ; c'est voulu (contact dans la bande), à juger par l'orchestrateur ;
  - jamais moins profond.
- `tests\scenarios\test_trafic_a_quai.py`, section « Fond au pied des faces de quai » (l. 486 et suivantes) ; les poses et les dents sont celles de l'étude, et les zones sont lues dans `monde\` de la copie :
  - `test_pied_de_quai_au_repos_sur_la_dent` (4 cas : port_2000 et manche Joannes Couvert, le_havre et manche quai 41) : avec et sans `quai`, pas d'échouage ; témoin à 6 m derrière la face : « echouage » ;
  - `test_pied_de_quai_appareillage_parallele_non_fige` (mêmes 4 cas) : trafic à 3 nd, non figé sur 115 m ;
  - `test_pied_de_quai_navire_joue_le_long_du_quai` (8 cas) : navire joué en RK4, posé 1 cm au large, lancé à 4 nd sans barre, non figé sur 30 m ; les marées essayées sont `maree_m` 1,0 et 6,0 sur port_2000 et le_havre, montante et descendante sur manche, aux deux quais ;
  - sur manche, `maree_pm_h` = −3 donne une marée montante au quai et +3 une marée descendante ; le port par défaut est Brest, et le sens a été relevé par `surelevation` sur 60 s (−3 : de 5,214 à 5,264 m ; +3 : de 4,681 à 4,652 m) ;
  - port_2000 et le_havre sont des zones à marée fixe : marée basse et haute y remplacent montante et descendante ; **c'est un écart au contrôle demandé**, pas un équivalent ;
  - `test_pied_de_quai_appareillage_rejoue_au_bit_pres` : appareillage du quai 41 sur `manche`, chargé deux fois, empreintes égales après 3000 pas.
- **Contre-épreuve**, correctif neutralisé (greffon `-p sans_b`, scratchpad `quai_fond\sans_b.py`) : 15 tests sur 16 échouent.
  - Le seul qui passe sans B : navire joué à Joannes Couvert, `manche`, `maree_pm_h` = −3 (montante). Ce cas ne prouve donc rien pour cette condition. Je n'en ai pas cherché la cause (dérive au large ou hauteur suffisante à cette heure) ; avec B, il passe aussi.

## Chiffres avant/après
| | avant (étude) | après |
|---|---|---|
| Trafic, appareillage parallèle | figé à 27,1 m (port_2000) et 6,4 m (le_havre) | non figé sur 115 m, 4 cas |
| Repos sur la dent | « echouage » | aucun échouage, avec et sans `quai` |
| Joué RK4, quai 41 | figé à 6,4 m (2 et 4 nd) | non figé sur 30 m, 8 cas, marées basse, haute, montante et descendante |
| Témoin à 6 m derrière la face | « echouage » | « echouage » |

## Non-régression
- `pytest -m "not lent"` de la copie, avant le correctif : 2529 passed, 69 skipped, 3 xfailed.
- Après le correctif : **2552 passed** (2529 + 23 nouveaux), 69 skipped, 3 xfailed (9 min).
- Lancés à part, après la collecte de la suite : le test de rejeu ajouté et les deux rejeux existants (3 passed), ainsi que le 8e test de la grille (8 passed).
- Les empreintes du banc (zone d'essai, `cote_terre` None) et `EMPREINTE_TRANSIT` (le navire en route ne touche aucun point à terre près d'un quai) sont comprises dans la suite.
- Rejeu : `test_a_quai_rejeu_au_bit_pres`, `test_deplacer_a_quai_journalise_et_rejoue_au_bit_pres`, plus le nouveau test de rejeu.

## Point 3 : ce qui retient un trafic à quai avant son premier point
- Rien dans la bande d'un pas (5 m) derrière la face.
- Le contact « ouvrage » est exempté par `quai` (`contacts.py` l. 195-196), et B efface désormais l'échouage dans cette bande.
- Un trafic qui porte `quai` et dont la route rentre dans le quai peut donc y pénétrer jusqu'à 5 m. Au-delà, ses points sont à terre et hors de portée de B : il se fige « echouage », comme avant.
- Le navire joué reste soumis au contact « ouvrage ».
- Rien n'a été ajouté (accord d'ETDEL requis).

## Non vérifié
- Aucun serveur ni Godot lancé ; la simulation RK4 a été faite par `Monde.avancer` dans les tests.
- Jonctions de faces réelles en ligne brisée (Quai des Amériques) : seul l'angle fabriqué est éprouvé.
- `controler_position` et `accoster` (`exercice.py`), ainsi que `publication.py` l. 544, lisent toujours `zone.hauteurs_eau`, sans B. L'écart de pose (au plus 1,45 m) est donc inchangé, et la pose à 0 m d'un navire joué reste refusée (« contact au départ »). C'est voulu par la tâche (« à terre » ne change nulle part ailleurs).
- Zone d'essai (règle inactive) et Antifer : non essayées.
- Banc complet (`--complet`) : non repassé ; seuls les tests du banc de la suite rapide l'ont été.

## § 5.8 : texte proposé (agent principal)
À ajouter dans `docs/10_physique.md` § 5.8, après « pied des ouvrages » :

> - **pied des faces de quai (zone du monde ; ETDEL, 27/11/2026, choix B)** :
>   - un point de carène lu à terre, à moins d'un pas de la grille d'une face de quai (le pas du niveau le plus fin au point), au droit du segment et d'un côté ou de l'autre, prend la hauteur d'eau lue à un pas devant la face, côté eau ;
>   - la règle ne s'applique pas si ce point-là est lui-même à terre (angle rentrant) ;
>   - près d'une face de quai, le mur que lit le fond est donc la face, et non l'isoligne PM95 qui en déborde de quelques décimètres ;
>   - le fond n'est jamais rendu moins profond ; « à terre », la carte, la pose à quai (`controler_position`) et les autres ouvrages (portes d'écluse comprises) ne changent pas ;
>   - aucune double correction quand la grille est déjà en eau au pied de la face (choix C, à venir chez Monde) ;
>   - même règle pour le trafic et le navire joué.

À ajouter aussi, en question ouverte : un trafic qui porte `quai` n'a aucune règle de fond dans la bande d'un pas derrière la face avant son premier point. Défaut : rien n'est ajouté ; la règle « ouvrage » reste exemptée jusqu'au premier point.

## Complément : retouches de la relecture (après cdb3254)
**Réponse** : les deux retouches sont faites dans `champs.py`, non commitées.
- Sur une dent, le coût revient de 0,90 à 0,60 ms par navire et par pas ; sans point à terre, de 0,55 à 0,49 ms.
- Les hauteurs sont identiques au bit près à celles de cdb3254 sur 61 440 états.
- La bande de B est désormais bornée à la profondeur de la face.

### Fichier
`pytheas/serveur/environnement/champs.py`, diff contre cdb3254 : +32 / −16.
- **`hauteurs_pied_des_quais`** (l. 148-180) :
  - elle reçoit les cotes des points (`cotes`) et une fonction `hauteur(cote)`, au lieu de `lire(n, e)` ;
  - la cote de q est lue une seule fois, puis réutilisée ;
  - le test de distance prend `min(pas, o.profondeur)` ; le point q reste à `pas`.
- **`_hauteur_des_cotes`** (l. 283-293) : cote → hauteur, avec les mêmes opérations que `hauteurs_points` (marée fixe nulle : `max(cote, 0)` ; sinon `max(cote + marée, 0)`). La marée est lue une fois au milieu du navire.
- **`_calculer`** (l. 437-445) :
  - près d'une face de quai d'une zone du monde : un seul `bathymetrie.cotes` sur tous les points (carène et berge), d'où viennent les hauteurs et la correction ;
  - ailleurs : `hauteurs_points`, inchangé.

### Mesures
Script `mesure_cout.py` au scratchpad.
- **Méthode** : `env._calculer` appelé en boucle, sans le cache, avec le même état ; meilleure de 5 séries de 3000 appels.
- **Cas** : `manche`, E-Flexer au quai 41, marée du monde ; « dent » = glissé de 6,8 m, un point à terre ; « sans point à terre » = 2 m au large.

| ms par navire et par pas | a71dbb1 (sans B) | cdb3254 | après retouches |
|---|---|---|---|
| sur une dent | 0,479 | 0,904 | **0,604** |
| sans point à terre | 0,471 | 0,550 | **0,493** |

Ce qui reste du surcoût sur une dent : `pas_au_point` (un `_repond` par niveau) et la lecture de la cote de q par face retenue. Je n'y ai pas touché, faute d'un gain sûr.

### Bit près
- Vidage des hauteurs de carène et du profil de berge (script `vidage_hauteurs.py`), avec le nouveau code puis avec cdb3254 :
  - zones et quais : 4 couples zone × quai, chacun à deux marées (celle de la zone ou du monde, et `maree_m` 6,0) ;
  - glissés de −40 à 120 m par pas de 0,25 m, à 6 écarts (−6 à +1 m), avec et sans `quai` ;
  - résultat : **61 440 états, octets identiques**.
- La borne `min(pas, profondeur)` ne change rien sur ces zones : la profondeur des faces y vaut déjà le pas du niveau le plus fin.
- Tests : `test_pied_des_quais.py`, 9 passed (dont le nouveau). `pytest -m "not lent"` : **2555 passed** (2552 + le test de rejeu et les 2 nouveaux tests de grille), 69 skipped, 3 xfailed.

### Test ajouté
`test_quai_couvert_par_un_niveau_grossier_bande_bornee_a_la_face`, sur une `BathymetrieNiveaux` fabriquée :
- un niveau de 5 m loin du quai ; le quai n'est couvert que par un niveau de 25 m ; la face a 5 m de profondeur ;
- `pas_au_point` vaut 25 m ;
- 3 m derrière la face, le point est corrigé (lu 25 m devant) ; 10 m derrière, il reste à terre (sans la borne, il aurait été corrigé).

### § 5.8 : question ouverte proposée pour ETDEL
> Un navire de trafic, avec ou sans `quai`, qui approche une face de quai à moins de 0,4 m/s (contact lent admis) peut y entrer jusqu'à un pas de la grille (5 m) sans être figé :
> - le contact « ouvrage » ne fige pas sous 0,4 m/s ;
> - B efface l'échouage dans la bande d'un pas derrière la face.
>
> Le trou existait déjà dans `main` sur 3 à 4 m (jusqu'à l'isoligne PM95) ; B l'étend à 5 m. **Défaut retenu : inchangé**, à voir à l'essai.

## Complément 2 : marée de `_hauteur_des_cotes` (après cf13dbc)
**Réponse** : le cas signalé, une marée variable sans monde de marée, ne peut pas se produire dans `EnvironnementZone`. Je n'ai donc rien modifié : `champs.py` est égal à cf13dbc.

**Pourquoi le cas n'existe pas** :
- `maree_variable` vaut exactement `self.monde is not None` (`champs.py` l. 254-255). Hors d'un monde, `hauteurs_points` prend donc toujours la branche « marée fixe » (`zone.hauteurs_eau`, marée fixe de la zone) ; `_hauteur_des_cotes` en suit les mêmes opérations.
- La branche « point par point » de `hauteurs_points` n'est prise que si `centre` est None. Dans cdb3254, le `lire` de q passait `centre=(n, e)` : q recevait déjà sa marée au milieu du navire, pas en q.
- Une marée de scénario (`maree_m`) est fixe : `avec_maree` met `maree_forcee`, et le fournisseur est créé avec `monde=None`.
- Une marée de zone variable (`[maree] modele` autre que « fixe ») est refusée par `depuis_zone_j12` (l. 219) : `ErreurMaree`.
- Les cas qui restent possibles sont déjà dans le vidage de 61 440 états, identiques à cdb3254 au bit près :
  - le_havre et port_2000 à `maree_m` 6,0 : `cote_terre`, sans monde de marée ;
  - le_havre et port_2000 sans marée de scénario ;
  - `manche`, marée du monde au milieu.

**Ce qui ferait changer la réponse** : réintroduire une marée variable sans monde, c'est-à-dire changer `maree_variable`. Il faudrait alors mettre en commun la lecture de la marée de `hauteurs_points` avec celle de `_hauteur_des_cotes`, comme le propose l'orchestrateur. Cela demande environ 10 lignes, et le test ne pourra être écrit qu'à ce moment-là.

Je n'ai pas relancé `pytest -m "not lent"` ni la mesure de coût, puisque rien n'a changé depuis le complément 1 : 2555 passed ; 0,604 et 0,493 ms par navire et par pas.

## Références
**Documents utilisés** : `CLAUDE.md` ; message de relecture de l'orchestrateur (cdb3254) ; `.claude/taches/quai_fond_face.md` ; `.claude/taches/journal/quai_appareillage_etude.md` ; `docs/10_physique.md` § 5.8 ; `pytheas/serveur/environnement/champs.py`, `uniforme.py` ; `pytheas/commun/bathymetrie.py`, `commun/zone.py` (`_quais_monde`, `a_terre`) ; `pytheas/serveur/physique/contact.py` (`obstacles_zone`, `IndexObstacles`) ; `tests/scenarios/test_trafic_a_quai.py` ; prototypes de l'étude, `scratchpad/test_quai_appareillage.py` et `test_quai_complements.py`.

**Documents utiles** : `docs/00_cadre.md` § 4.5, § 4.8 ; `docs/50_postes.md` § 9.3 ; `docs/30_monde.md` § 7.10.1 ; `.claude/taches/journal/quai_fond_et_faces.md`.
