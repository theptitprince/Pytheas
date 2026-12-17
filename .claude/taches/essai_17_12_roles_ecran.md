<!-- ETDEL © 2026 — tâche : écran resté sans rôle au lancement, journaux du serveur et des postes (essai du 17/12/2026) -->
# Écran resté sans rôle au lancement ; journaux

Chantier `roles_ecran`, branche `chantier/roles_ecran`. Rapport : `.claude/taches/journal/essai_17_12_roles_ecran.md`.

## Retour d'ETDEL (17/12/2026, dossier d'essai, un seul PC à deux écrans)
« Encore une fois un écran n'a pas pris son rôle au déclenchement de l'exo… ou alors je n'ai pas lancé le bon exécutable ? » Puis : « J'avais prévu que la fenêtre soit un tout-en-un vue + conning, et il me semblait que j'avais lancé Vue… dans ce cas-là ça aurait dû marquer que je n'avais pas lancé le bon, non ? » Il n'a pas vu de message « lancer Phileas Vue sur cet écran ».

## Diagnostic rendu par lecture (rien de rejoué : à prouver d'abord)
- La place « conning complet » de la cabine portait le rôle `vue_conning` (rôle de Phileas Vue) ; sur l'écran 2 tournait très probablement Phileas Instruments. Au lancement le serveur lie la session (`reseau.py` l. 1598-1601) ; le poste refuse le rôle que son application ne montre pas (`poste.gd` l. 745-752, `applications.gd` l. 62-78) et reste à l'écran de configuration, avec le texte de `ecran_configuration.gd` l. 98-99.
- Rien n'empêche ni ne signale ce cas : `configurateur.gd` l. 293-305 (`regler_roles`) accepte tout rôle ; `modele_cabine.gd` l. 526-545 (`attribuer`) ne suit l'application que pour radar et ECDIS ; `cabines.py` l. 317-385 et `reseau.py` l. 1834 ne comparent pas rôle et application d'une fenêtre pilotée. `Phileas/outils/verifier_configurateur_roles.gd` l. 38 impose qu'un Instruments déposé sur `vue_conning` garde `vue_conning`.
- Même symptôme le 14/12 (`.claude/taches/journal/essai_14_12_reconnexion.md`, « place de la vue prise par Instruments »).
- Doute qui reste : ETDEL pense avoir lancé Phileas Vue et n'a vu aucun message.

## À faire
1. **Reproduire d'abord**, en vrai : serveur en `--preparation`, cabine chargée depuis l'exemple `exemple_deux_ecrans`, une fenêtre Phileas Instruments sur une place `vue_conning`, lancer puis déclencher. Capturer ce que montre la fenêtre (`captures\essai_17_12\`, hors dépôt). Essayer aussi l'ordre des faits du 17/12 : cabine supprimée puis rechargée pendant que les fenêtres sont connectées, Phileas Vue déjà placée « vue droite » sous un serveur précédent. Si le défaut d'ETDEL ne se reproduit pas ainsi, le dire à l'orchestrateur avant de coder.
2. **Remède, selon l'attente d'ETDEL (« ça aurait dû marquer que je n'avais pas lancé le bon »)** :
   - sur la fenêtre : un message qu'on ne peut pas manquer, qui nomme l'application lancée et celle que la place attend ;
   - au poste instructeur : la place dont l'écran présent fait tourner une autre application que celle de son rôle est signalée au configurateur (comme un écran absent, avec les deux noms), et rappelée par une notification à « Lancer », sans rien bloquer ; le serveur la signale dans l'état des cabines ;
   - au configurateur : les rôles que l'application présente sur l'écran ne peut pas montrer sont grisés dans la liste.
   - Le rôle d'une place ne change pas tout seul quand on y dépose une autre application (comportement d'aujourd'hui gardé).
3. **Journal du serveur dès le démarrage** : les lignes d'avant le premier lancement (ouverture des sessions, écrans annoncés) ne sont pas gardées (`serveur/__main__.py` l. 322-325 et 704-712). Les garder en mémoire (file bornée) et les écrire en tête du `serveur.log` de la première session.
4. **Un journal par application de Phileas** : Vue, Instruments, Radar et ECDIS partagent `user://logs/godot.log` et s'écrasent (`accueil.gd` l. 390-391). Un fichier par application et par processus, sans changer le dossier des réglages.

## Vérifications
- Essai automatique du cas : écran piloté d'application Instruments placé `vue_conning`, puis `lancer` : le signalement attendu est là (`tests/serveur/test_reconnexion.py`, contrôles GDScript `verifier_configurateur_roles.gd`, `verifier_reconnexion.gd`).
- Essais ciblés ; pas de suite complète.
- Contrôle réel rejoué après le remède, captures à l'appui.

## Règles
- Protocole : un champ de plus dans l'état des cabines est un ajout compatible, décidé ici par l'orchestrateur ; `PROTOCOLE_RESEAU.md`, ses exemples et les essais suivent. `protocole.py`, `protocole.gd` et `PROTOCOLE_RESEAU.md` sont partagés avec le chantier `scenarios` : n'y toucher que les cabines.
- Fichiers d'un autre chantier en cours, à ne pas toucher : `instructeur.gd`, `salle.py`, `bibliotheque.py`, l'ECDIS.
- Commits sur la branche du chantier, identité `theptitprince` par variables d'environnement, sans mention de l'outil ; ni push ni fusion.
- Avant tout essai qui ouvre des ports réseau (pytest du serveur, lancement réel), demander le signal à l'orchestrateur.
- L'ordinateur s'éteint à 23 h le 17/12 : tout commité avant 22 h 45, avec un « État pour une reprise » en tête du rapport.

## Références
Documents utilisés : `docs/50_postes.md` § 10.2, § 11, § 13, « À faire » 0.31.0 ; `.claude/taches/journal/essai_14_12_reconnexion.md` ; `Pytheas/pytheas/serveur/cabines.py`, `reseau.py`, `__main__.py` ; `Phileas/poste/poste.gd`, `Phileas/instructeur/configurateur.gd`, `modele_cabine.gd` ; `Phileas/outils/verifier_configurateur_roles.gd`.
Documents utiles : `docs/90_organisation.md` § 14 ; `Pytheas/PROTOCOLE_RESEAU.md` ; `Pytheas/CHANGELOG.md`, section « En cours ».
