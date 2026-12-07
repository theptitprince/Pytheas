<!-- ETDEL © 2026 — rapport : Phileas Radar, numéros des cibles (TARGET ID) et commande d'impulsion SP/MP/LP (J20, 0.39.0) -->
# Phileas Radar : TARGET ID et impulsion SP/MP/LP — rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`). Seul fichier modifié : `poste/radar/ecran_radar.gd`. Rien de commité. Serveurs d'essai arrêtés par leur PID ; fenêtres placées à `--position -6000,-6000`.

## Ce qui est fait
1. **TARGET ID** (UG 8.4) :
   - ligne « TARGET ID » ajoutée en 6ᵉ ligne du menu TARGET, après CANCEL TRK TARGETS, avec sa valeur à droite ;
   - un clic gauche passe d'un choix à l'autre ; un clic droit ouvre la liste OFF / NUMBER, le choix courant coché ;
   - défaut NUMBER (`# ESTIME`, source dans le commentaire) ;
   - avec NUMBER, le numéro s'écrit à côté de chaque cible du cercle vidéo : en acquisition, suivie ou perdue ;
   - le numéro va dans le quart opposé au vecteur, hors du carré de la fiche. Les deux axes séparent le numéro du vecteur, qui ne peuvent donc pas se chevaucher. Sans vecteur, il va en bas à gauche, comme sur l'image du PCBME ;
   - avec OFF, aucun numéro, même pour la cible de la fiche ; le carré de la fiche reste.
2. **Impulsion** (UG 3.6) :
   - **Clic gauche** : cycle SP, MP, LP, MP, SP sur les seules impulsions permises à l'échelle. Le sens de parcours est gardé dans `_sens_impulsion`.
   - **Clic droit** : liste SP / MP / LP sous la touche, l'impulsion courante cochée. Un clic gauche sur une ligne la choisit. Un clic droit sur la liste la ferme sans rien changer : `_fermer_au_clic_droit` la ferme à l'appui, avant que le relâchement ne choisisse une ligne.
   - **Impulsion non permise** à l'échelle : message « Invalid Range for Pulse Length », écrit en jaune pendant 3 s dans la case du bas (mécanisme `_aide` existant) ; rien ne change.
   - **Touche en veille** : clics sans effet, puisque la touche n'est pas affichée en veille (UG 3.6).
   - **Changement d'échelle** : le code ne le faisait pas. Il remettait l'impulsion à « selon l'échelle » (serveur), donc avec retour automatique. Corrigé : l'impulsion courante est gardée si elle est permise, à la durée de cette échelle ; sinon, le serveur prend celle de l'échelle. `_suivre_mouvement` envoie désormais l'impulsion avec chaque portée.
   - **Journal** : la ligne « vidéo reçue » s'écrit aussi à chaque changement d'impulsion.
   - **Clé d'essai** `impulsion=SP|MP|LP` : choix dans la liste, comme une ligne cliquée.

## Écarts à la notice
- **NAME et BOTH** absents : ils attendent le nommage des cibles, non fait.
- **Place de TARGET ID dans le menu** : le texte de la notice ne donne pas l'ordre des lignes du menu ; elle a été mise en dernier.
- **Impulsion non permise après un changement d'échelle** : la notice ne dit pas laquelle la remplace. Elle est remplacée par celle de l'échelle choisie par le serveur (`IMPULSION_AUTO`).

## Résultats des contrôles
- **Import** : `--import` et `--check-only` de `ecran_radar.gd` sans erreur. 4 lancements réels avec le serveur du chantier `radar` (`essai_radar_trafic.toml`, `--radar ferry_eflexer`) : 0 SCRIPT ERROR. Les lignes « ERROR: BUG… leaked at exit » viennent de l'arrêt forcé de Godot après la capture.
- **Cycle de l'impulsion**, clics réels simulés sur la touche, d'après le journal des rayons reçus :
  - **1,5 NM** : SP 0,15 → MP 0,3 → SP 0,15 → MP 0,3 ;
  - **passage à 3 NM** : MP gardé (0,3 µs), puis LP 0,7 → MP 0,3 → SP 0,15 → MP 0,3 → LP 0,7 ;
  - **passage à 6 NM puis 12 NM** : LP gardé (0,7 puis 1,2 µs), puis MP 0,5 → LP 1,2 → MP 0,5 ;
  - **retour 12 → 6 → 3 → 1,5 NM** : MP gardé (0,5, 0,3, 0,3 µs), sans retour à SP ;
  - le cycle est passé deux fois, avec le même résultat.
- **Liste et impulsion refusée** :
  - liste au clic droit, MP coché : capture `impulsion_liste_refus_1_5nm` ;
  - LP choisi à 1,5 NM : message affiché, SP gardé : capture `impulsion_refusee_lp_1_5nm`.
- **TARGET ID**, 6 NM, trois acquisitions à 20 s (chalutier, ferry, un point vide qui devient perdu) :
  - NUMBER : numéros 1, 2, 3 lisibles, sans chevauchement du vecteur, du symbole ni du carré : capture `target_id_number_6nm` ;
  - clic gauche sur la ligne → OFF : plus aucun numéro, carré gardé ; clic droit → liste avec OFF coché : capture `target_id_off_liste_6nm`.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`.

## Non vérifié
- **Listes à la souris réelle** : choix d'une ligne de la liste (impulsion ou TARGET ID) d'un clic gauche, et fermeture par un clic droit sur la liste. Le choix est passé par la clé d'essai et l'ouverture par le clic droit simulé.
- **Impulsions SP à 0,75 NM et moins** (0,07 µs) : non parcourues.

## Questions (avec leur défaut)
1. **Place de TARGET ID dans le menu TARGET.** Défaut : dernière ligne.
2. **Numéros avec TARGET ID OFF.** La cible de la fiche n'a plus de numéro. Défaut : aucun numéro, le carré seul.
3. **Impulsion non permise après un changement d'échelle.** Défaut : celle de l'échelle choisie par le serveur. Autre choix : la plus proche permise (LP → MP, SP → MP).
4. **Casse du message.** Défaut : « Invalid Range for Pulse Length », comme la notice. Les autres messages de l'écran sont en capitales.

## Références
### Documents utilisés
- Sperry, *BridgeMaster E Radar User Guide* 65800010A : 3.6 (Radar Transmission Pulse Length), 8.1, 8.4 (Target IDs).
- Tâche `.claude/taches/phileas_radar_cibles_impulsion.md` ; rapport `.claude/taches/journal/phileas_radar_bandes.md`.
- `pytheas/serveur/capteurs/radar/antenne.py` (chantier `radar`) : `IMPULSION_AUTO`, `impulsion_choisie`.

### Documents utiles
- CEI 62288 et OMI SN.1/Circ.243/Rev.2 (symboles des cibles) ; `docs/20_instruments.md` § 6.3.
