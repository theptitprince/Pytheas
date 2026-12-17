<!-- ETDEL © 2026 — tâche : suppression des scénarios et explorateur d'exercices (essai du 17/12/2026) -->
# Scénarios : tous supprimables, puis explorateur d'exercices

Chantier `scenarios`, branche `chantier/scenarios`. Rapport : `.claude/taches/journal/essai_17_12_scenarios.md`.

## Retours et décisions d'ETDEL (17/12/2026)
- « Je ne peux pas supprimer l'exo "essai petits fonds - KVLCC" ; plusieurs exos ne sont pas supprimables. » Décision : « on doit pouvoir supprimer tous les exos qu'on veut, aucun n'a de raison de rester imposé dans la liste du simu ».
- « Un explorateur d'exercice permettant de gérer en masse les exos serait chouette… pouvoir choisir plus facilement l'exo, avoir des infos : nombre de cabines, nombre de trafic, zone, commentaire ; quand on sélectionne et qu'on l'ouvre, on le retrouve dans le panneau instructeur. » Décision : version minimale si le temps le permet.

## Faits établis (lecture du code)
- Le serveur refuse de supprimer un scénario de la bibliothèque : `Pytheas/pytheas/serveur/salle.py` l. 828-829, remonté par `reseau.py` l. 1873-1881.
- Poste instructeur : « scénario %s supprimé » écrit dès l'envoi, sans attendre l'accusé (`Phileas/instructeur/instructeur.gd` l. 1701) ; confirmation « scénario enregistré » pour tous (l. 674) ; liste `titre (nom)` (l. 2240-2250).
- La liste publiée ne porte que `nom` et `titre` (`salle.py` l. 149-177, `protocole.py` l. 1500-1506, `protocole.gd` l. 2885-2888). Le TOML porte déjà `[identite] description` (lue, `bibliotheque.py` l. 1593, jamais publiée), `[simulation] zone`, `[[navires]]` avec leur cabine.
- Actions au protocole : `charger`, `enregistrer`, `supprimer`. Pas de renommage.

## Étape 1 — tous les scénarios se suppriment (à commiter seule, d'abord)
- Serveur : un scénario livré (`bibliotheque\scenarios`) se supprime comme un scénario enregistré. Les essais qui imposaient le refus sont accordés à la décision.
- Poste : confirmation sans « enregistré » ; « supprimé » écrit à l'accusé, le refus affiché sinon.
- Au rapport : ce que fait une reconstruction du dossier d'essai (`installation\construire.ps1` relivre les scénarios livrés : un scénario livré supprimé revient). Ne pas changer la construction : c'est une question pour ETDEL.

## Étape 2 — explorateur d'exercices, version minimale
- Protocole, ajout compatible décidé par l'orchestrateur : chaque entrée de la liste des scénarios porte en plus `zone` (texte), `description` (texte, vide si absente), `navires_joues` (entier : navires avec cabine), `trafic` (entier : les autres), `cabines` (liste des noms distincts), `livre` (booléen). Calculés là où le titre est déjà lu, sans nouvelle lecture. `PROTOCOLE_RESEAU.md`, ses exemples et les essais du protocole suivent (Python et GDScript). Un poste antérieur ignore ces champs.
- Poste instructeur : une fenêtre « Exercices » (nouveau fichier `Phileas/instructeur/explorateur_scenarios.gd`, un bouton dans `instructeur.gd`) : liste triable à colonnes titre, zone, navires joués, trafic, cabines, origine (livré ou enregistré), description en pied ; double-clic ou « Ouvrir » = `charger` (la préparation apparaît dans le panneau comme aujourd'hui) ; sélection multiple et « Supprimer » = un `supprimer` par scénario, après une seule confirmation qui les nomme. Libellés en français.
- Rien de plus : ni renommage, ni dossiers, ni filtre, ni édition du commentaire.

## Vérifications
- Essais ciblés (Python du protocole et de la salle, contrôles GDScript de l'instructeur) ; pas de suite complète.
- Contrôle réel : serveur en `--preparation`, poste instructeur, capture de la fenêtre dans `captures\essai_17_12\` (hors dépôt) ; suppression d'un scénario livré dans une copie de la bibliothèque, jamais dans `_SIMU_ESSAI`.

## Règles
- Commits sur la branche du chantier, identité `theptitprince` par variables d'environnement, sans mention de l'outil ; ni push ni fusion.
- Fichiers d'un autre chantier en cours, à ne pas toucher : `configurateur.gd`, `modele_cabine.gd`, `poste.gd`, `cabines.py`, `serveur/__main__.py`, l'ECDIS. `protocole.py`, `protocole.gd` et `PROTOCOLE_RESEAU.md` sont partagés avec le chantier `roles_ecran` : n'y toucher que la liste des scénarios.
- Avant tout essai qui ouvre des ports réseau, demander le signal à l'orchestrateur.
- L'ordinateur s'éteint à 23 h le 17/12 : tout commité avant 22 h 45, avec un « État pour une reprise » en tête du rapport. L'étape 2 inachevée reste sur la branche, l'étape 1 doit pouvoir se fusionner seule.

## Références
Documents utilisés : `docs/50_postes.md` § 10.1, § 10.2, § 10.4 ; `docs/00_cadre.md` § 4.4 ; `Pytheas/PROTOCOLE_RESEAU.md` ; `Pytheas/pytheas/serveur/salle.py`, `reseau.py`, `bibliotheque.py` ; `Pytheas/pytheas/commun/protocole.py` ; `Phileas/instructeur/instructeur.gd` ; `Phileas/reseau/protocole.gd`.
Documents utiles : `docs/90_organisation.md` § 14 et § 15 ; `Pytheas/CHANGELOG.md`, section « En cours ».
