<!-- ETDEL © 2026 — rapport L4 : portes d'écluse, forçage au poste instructeur (27/11/2026) -->
# L4 — poste instructeur : forçage des portes (Phileas, `chantier/portes`, depuis 3f30e98)

## Fait
- `reseau/protocole.gd` : `champs.portes[].forcee` (absent = faux), `monde.portes_fermees` (absent = `[]`), `environnement.portes_forcees` (tableau de chaînes ou null, admis seul), émetteur `Protocole.environnement(..., portes_forcees)`. Forme canonique identique à Pytheas.
- `reseau/client_pytheas.gd` : `regler_portes_forcees(ids)` (jeu complet, relu avant envoi).
- `couche_champs.gd` : porte forcée = rouge de la porte fermée + âme blanche et disque blanc au milieu ; nom au survol suivi de « (forcée) ».
- `panneau_environnement.gd` : section « PORTES D'ÉCLUSE — VÉRITÉ », une case par porte (libellé = nom) ; chaque changement envoie le jeu complet ; état local conservé tant qu'un envoi attend son accusé, sinon recalé sur `champs` ; accusé et erreur du serveur affichés.
- Cabine : rien de neuf ; `portes_fermees` est lu sans erreur (canonique).

## Preuves
- `verifier_protocole.gd` sur `chantiers\portes\pytheas\commun\exemples_protocole` (c9deae6) : 205 valides relues à l'identique, 245 invalides refusées, 0 faute (avant : 18 fautes).
- Script headless hors dépôt : panneau construit, cases lues depuis `champs`, coche P1 puis décoche P3 → messages `{"type":"environnement","id":40,"portes_forcees":["P3","P1"]}` puis `{"id":41,"portes_forcees":["P1"]}`, relus valides.
- Capture : `captures\maree_portes\04_porte_forcee.png` (ouverte verte, fermée rouge, forcée rouge marquée avec nom « (forcée) » au survol).
- Aucun processus Godot laissé par ce lot.

## Pas fait
- Essai avec le vrai serveur (lot suivant) ; la case est en place dans le panneau mais le panneau complet n'a pas été capturé avec la vraie carte ; survol testé via `couche.curseur`.
- Pas de bouton « tout lever » (non demandé).

## Références
- `.claude/taches/portes_ecluse_forcage.md` ; `journal/portes_ecluse_forcage_l2.md` ; `journal/phileas_maree_portes_l5.md` ; `docs/50_postes.md` ; `docs/00_cadre.md`.
