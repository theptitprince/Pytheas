<!-- ETDEL © 2026 — rapport L3 : portes d'écluse, contact d'une porte fermée visible en cabine (27/11/2026) -->
# L3 : une porte fermée visible en cabine est un contact (065b23f, `chantier/portes`, depuis c9deae6)

## Fait
- `physique/contact.py` : `obstacles_porte(porte)` renvoie deux faces `OUVRAGE`, le segment décalé de ±e/2 le long de chacune de ses deux normales (`_normales` existante), normales opposées, `raideur=None` (pénalité du quai nu), `FROTTEMENT_OUVRAGE` et `AMORTISSEMENT_OUVRAGE`. Nom = `porte.nom` (l'id s'il est vide). Segment dégénéré : `()`. `EPAISSEUR_PORTE = 1.0` m `# ESTIME` (ordre de grandeur d'une porte busquée en acier), sauf si `porte.epaisseur` est donnée.
- `environnement/champs.py` : `EnvironnementZone.portes_fermees(pas, forcees)` donne l'index (`IndexObstacles` existant) des faces des portes `cabine` fermées, d'après `portes_effectives(instant(pas), forcees)`, dans l'ordre du fichier. Il est calculé une fois par pas (cache `(pas, forcees)`) et vaut `None` sans porte visible. Dans `_calculer`, les faces proches (même `proches(n, e, rayon du navire)`) s'ajoutent après les obstacles de la zone. Sans porte visible, aucun calcul n'est fait et le tuple d'obstacles reste le même objet. `IndexObstacles`, le placement à quai et `serveur/contacts.py` sont inchangés.
- Figeage : rien de neuf. Le contrôleur fige au-delà de 0,4 m/s avec la cause « ouvrage » et l'objet `obstacle.nom`, c'est-à-dire le nom de la porte (vérifié par un test).

## Choix et écart à la consigne
- **Profondeur de chaque face : e/2, au lieu de e.** Avec une profondeur e, la bande de chaque face couvre toute la porte. Une étrave entrée de 0,1 m dans la face Sud donnait donc δ = e sur la face Nord, qui la tirait au travers (vérifié). Avec e/2, chaque face porte sa moitié, comme la règle des ouvrages minces (demi-largeur). Test : `test_la_face_opposee_ne_tire_pas_un_navire_qui_entame_la_premiere`.
- **Objet du figeage : le nom, pas l'id.** Les 10 noms de `monde/manche/plans_eau.json` sont uniques. Les quais publient aussi leur nom.

## Preuves
Tests neufs : `tests/hydro/test_portes_contact.py`, 12 tests. Chaîne réelle : `Monde.avancer`, `EnvironnementZone` sur une marée de monde fabriquée (porte « P » `cabine`, segment de 60 m en n = 500), `ControleurContacts`, E-Flexer de la bibliothèque (ddl de sa fiche), forçage par `regler_portes`.
- Deux faces opposées en ±e/2, profondeur e/2, raideur None. Épaisseur lue : 2,0 m donne ±1 m ; absente, ±0,5 m.
- Environnement : porte ouverte, aucun obstacle ; forcée fermée, 2 faces ; fermée par la marée (t = P/4), 2 faces ; à 1000 m, rien ; non `cabine` et forcée, rien, et `portes_fermees` vaut None. Sans porte visible (pas de marée du monde, ou porte non `cabine`), `env.obstacles is` le tuple de la zone. `portes_effectives` n'est appelé qu'une fois par pas, quels que soient la position et le nombre d'appels.
- À 0,3 m/s contre la porte forcée fermée (30 s) : pas de figeage, l'étrave n'entre jamais de plus de 0,3 m, le navire est repoussé (u ≤ 0 à la fin).
- À 0,5 m/s : figé, cause « ouvrage », objet « Porte d'essai », vitesse normale > 0,4.
- Porte ouverte : franchie à 0,5 m/s. Porte fermée par la marée : contact (figé à 0,5). Porte fermée non `cabine` : franchie.
- `pytest -m "not lent"` : 2482 passés, 81 ignorés, 3 xfail, 0 échec.
- `tests/serveur/test_sessions.py` (rejeu au bit près compris) et `tests/banc/test_empreintes.py` (toutes campagnes, lentes comprises) : 28 passés, 0 échec. Les empreintes du banc sont inchangées.

## Essai « porte qui se ferme sur un navire à l'arrêt »
Conditions : E-Flexer machine stoppée, sans vent ni courant, forçage au pas 50, relevé pendant 60 s (scripts dans le scratchpad, monde fabriqué). Aucun cas ne diverge, aucun n'est figé, et aucune vitesse ne dépasse 0,4 m/s (maximum 0,313 m/s).

| Cas | Ce qui se passe | Chiffres |
|---|---|---|
| Coque en travers au milieu, cap 000 | **Tenu**, rien ne bouge | u = v = r = 0 exactement : les deux faces, écrasées de e/2 chacune (F_n = 27,3 MN), s'annulent au même point |
| Avant en travers (0,35 Lpp), cap 000 et cap 030 au milieu | Tenu | u = v = r = 0 exactement |
| Étrave 0,2 m en deçà de l'axe (dans la seule face Sud), cap 000 | **Éjecté** vers le Sud, comme un quai | pic 0,313 m/s à t + 0,8 s, puis 0,215 m/s à 60 s, étrave à 15,8 m de l'axe |
| Même cas, cap 020 | Éjecté | pic 0,289 m/s, r ≤ 0,068 °/s, +3,5° de cap en 60 s |
| Étrave 0,45 m en deçà de l'axe | Éjecté doucement | pic 0,052 m/s |
| Coque en travers, en dérive u = v = 0,1 m/s, r = 0 | Tenu après amortissement | V < 0,001 m/s en 10 s, déplacement de 5 cm, cap −0,013° |
| Coque en travers, en dérive u = v = 0,1 m/s, r = 0,1 °/s | **Pivote** autour du point de contact, lentement | r passe de 0,098 à 0,080 °/s en 60 s, cap +5,3°, u ≈ +0,02 m/s, 0,86 m au travers de la porte |

**Écart observé, pincement non instable.** Le module place chaque contact en un seul point (le premier sommet le plus enfoncé). Les deux faces poussent donc au même point du bordé, et la porte ne retient pas le lacet. Un navire déjà en giration lente quand la porte se ferme continue de pivoter autour de ce point, et sa coque traverse la porte. C'est sans danger numérique, mais faux physiquement. Je n'ai rien retouché. Une correction, par exemple deux points de contact aux extrémités de la ligne coupée, changerait `penetration` et le module « contacts », donc aussi les quais : c'est à décider.

## Écarts connus
- Épaisseur estimée à 1 m (`EPAISSEUR_PORTE`, `# ESTIME`) tant que Monde ne livre pas `epaisseur`.
- Une épaisseur mince livrée par Monde pourrait être traversée sous 0,4 m/s. Pénétration de l'ordre de v/ω ≈ 0,2 m à 0,3 m/s pour l'E-Flexer, qui doit rester inférieure à e/2.
- Pivot du navire pincé (voir l'essai).
- Une porte qui se ferme sur une coque n'est ni un abordage ni un figeage. Elle est seulement simulée (règle du quai, question 3 de la tâche).

## Pas fait
- Aucun essai serveur réel, ni sur le monde distribué (aucune porte n'y est `cabine`). C'est à faire en L5.
- `docs/10_physique.md` n'est pas touché (hors des fichiers autorisés). Les deux questions ci-dessous sont à y porter par l'agent principal.

## Questions (défaut entre parenthèses)
1. Profondeur e/2 par face au lieu de e ? (oui, sinon un navire est tiré au travers)
2. Pivot du navire pincé : deux points de contact par face pour un contact en ligne ? (plus tard, au jalon Amarrage, avec un essai des quais ; noté pour l'instant)

## Références
- `.claude/taches/portes_ecluse_forcage.md` ; rapports L1 et L2.
- `docs/10_physique.md` § 5.8, § 5.10 ; `docs/00_cadre.md` § 4.5, § 4.8.
- `docs/recherches/j6a_contacts_accostage.md`.
