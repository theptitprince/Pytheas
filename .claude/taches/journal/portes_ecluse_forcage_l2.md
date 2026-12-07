<!-- ETDEL © 2026 — rapport L2 : portes d'écluse, protocole et publication (27/11/2026) -->
# L2 — forçage au protocole, état effectif publié, portes fermées en cabine (c9deae6, `chantier/portes`, depuis 54a2c4a)

## Fait
- `protocole.py` : `environnement.portes_forcees` (tableau de chaînes ou null, dans `_au_moins_un`), `lire_portes_forcees` ; `champs.portes[].forcee` (booléen, défaut faux) ; `monde.portes_fermees` (tableau de chaînes, défaut `[]`). Version inchangée.
- `reseau._environnement` : ids contrôlés avant tout dépôt (id inconnu ou zone sans portes : `erreur` « porte(s) inconnue(s) : … », rien appliqué) ; exercice : `monde.regler_portes` ; préparation : `salle.preparation["_portes_forcees"]` + `monde.portes_forcees` de l'aperçu ; message de portes seul : même sortie anticipée que la marée seule (aperçu rediffusé en préparation).
- `publication_champs` : `ouverte` = `portes_effectives(t, forcees)`, `forcee: true` écrit seulement si vrai. `publication.portes_fermees_cabine` + `message_monde` : liste triée des portes `cabine` ET fermées (effectif), champ absent si vide ; ni segment ni drapeau de forçage.
- `maree_monde.Porte` : `cabine` (bool, clé `"cabine"` de `plans_eau.json`, absente = faux) et `epaisseur` (m, facultative, None).
- `monde.environnement_effectif` : `portes_forcees` des réglages remplacé dès qu'il diffère de `self.portes_forcees` (la levée `[]` après un forçage du scénario efface).
- Scénario `[environnement] portes_forcees` (ajout du coordinateur) : `bibliotheque.py` (clé admise, tableau de chaînes), `exercice.reglages_scenario`, `salle.py` (préparation lue du scénario, recopiée à l'écriture, abandonnée si la zone change, aperçu), `exercice.verifier_portes_forcees` (ErreurBibliotheque « porte(s) inconnue(s) de la zone » au chargement de l'exercice et de l'aperçu).
- Exemples : valides `environnement_portes_forcees`, `environnement_portes_levees`, `monde_portes_fermees`, `champs` (porte `forcee`) ; invalides `environnement_portes_forcees_nombre`, `environnement_portes_forcees_chaine`, `champs_porte_forcee_chaine`, `monde_portes_fermees_objet`. `PROTOCOLE_RESEAU.md` : lignes de tableaux et historique.

## Choix
- Les défauts de la forme canonique (`portes_forcees` null, `portes_fermees` `[]`) ont gagné 12 `lu` d'exemples existants (`environnement*`, `monde*`), trames inchangées, comme pour les ajouts précédents (noté dans l'historique du protocole).
- Accusé de l'environnement : inchangé (ne porte pas les portes).
- Cas limite non traité : message portant à la fois une marée neuve et des portes, dont les ids ne seraient valables que dans le nouveau monde de marée : contrôle sur le monde retenu avant le message.

## Preuves
- Zones sans portes : `message_champs` et `message_monde` (essai_eflexer_petits_fonds, zone `essai`, 60 pas) identiques à l'octet à 176a7cc (`git archive` dans le scratchpad : 15482 et 579 octets, mêmes empreintes).
- Compatibilité : lecture du Phileas d'avant (main 3f30e98, copie hors dépôt, godot 4.7.2 headless, `verifier_protocole.gd`) : `reseau/protocole.gd` ne garde que les champs documentés (lecteur du lot « champs inconnus ignorés ») ; `champs.portes[]` construit explicitement ses clés (`forcee` ignorée), `monde` idem (`portes_fermees` ignoré) : aucune erreur, les trames sont acceptées. Le vérificateur échoue seulement sur la forme canonique (« lu » : défauts et champs nouveaux inconnus du GD) pour 16 trames valides et accepte 2 invalides (`champs_porte_forcee_chaine`, `monde_portes_fermees_objet`) ; 2 trames `environnement_portes_*` y sont refusées (aucun des champs connus : le Phileas d'avant n'émet jamais ce message). À corriger côté Phileas (L4).
- Rejeu : `tests/serveur/test_sessions.py` 8 passés dont le rejeu au bit près d'une session sans genre `portes`.
- Tests neufs `tests/environnement/test_portes_protocole.py` (6) : champs `forcee` et `ouverte` effective ; `portes_fermees_cabine` (cabine/fermée/forcée/marée basse/aucune `cabine`) sur monde fabriqué ; réseau : forçage accepté, id inconnu refusé sans effet (visibilité du même message non appliquée), levée ; zone sans porte refusée ; levée `[]` après forçage du scénario (réglages effectifs sans porte, journal `(0, [])`) ; scénario avec id inconnu refusé. Vérifié aussi à la main : scénario TOML avec `portes_forcees = ["P1"]` lu puis refusé au chargement (zone `essai`).
- `pytest -m "not lent"` : 2471 passés, 81 ignorés, 3 xfail, 0 échec ; exemples du protocole (valides relus, invalides refusés) inclus.

## Pas fait / pas vérifié
- Chemin de la préparation (`_environnement` hors exercice, scénario écrit depuis la préparation) codé sur le modèle de la marée, non testé (il exige asyncio et une salle réelle) ; aucun essai serveur réel de bout en bout.
- Aucune zone du monde avec portes dans cette copie (`monde/` ne contient que `essai`) : la preuve octet à octet porte sur une zone sans portes.
- Phileas (GD : lecteur des champs, défauts de la forme canonique, vérificateur) : hors lot, L4.
- Version du protocole (tableau d'en-tête) non retouchée.

## Références
- `.claude/taches/portes_ecluse_forcage.md` ; rapport L1 `portes_ecluse_forcage_l1.md` ; `docs/10_physique.md` § 5.8 ; `docs/00_cadre.md` § 4.5, § 4.8 ; `pytheas/commun/PROTOCOLE_RESEAU.md`.
