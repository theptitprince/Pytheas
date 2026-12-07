<!-- ETDEL © 2026 — tâche : Phileas ECDIS, corrections après le premier essai d'ETDEL -->
Tâche (agent interface), suite des tâches `phileas_ecdis_*.md` : même chantier Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis_phileas` (branche `chantier/ecdis`, dernier commit a1088d2), même périmètre (`poste/ecdis/`), mêmes règles. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix.

**Premier essai d'ETDEL (15/11/2026)**, ses remarques telles quelles, à traiter une par une : cause trouvée dans le code, correction, vérification. Lancement réel : serveur du chantier Pytheas `ecdis` avec `essai_eflexer_petits_fonds.toml` (le navire s'y appelle `propre`), Phileas `--role ecdis --navire propre`, sans fenêtre visible.

1. **« ERBL semble ne pas fonctionner »** : refais le parcours à la souris tel qu'un utilisateur le ferait d'après la notice (ch. 10, UG 10-1 et suivantes ; boutons ERBL 1 et 2 de la Lower Toolbar, réglage de l'EBL et du VRM, clic droit Adjust EBL/VRM). Trouve ce qui ne marche pas (rien ne s'affiche ? pas de réglage possible ? valeurs « Off » qui ne s'allument pas ?) et corrige ; ERBL utilisable à la souris comme sur l'appareil.
2. **Ordre des fenêtres flottantes** (Docking, Steering Mode & Route Info, Cursor, Bearing to Wheelover, fenêtres de fonction…) : un clic sur la barre de titre ou dans la fenêtre la met au premier plan.
3. **HUD (True Wind, Relative Wind, Rudder…)** : en le déplaçant, s'il passe derrière une fenêtre, la prise est perdue. Le glisser doit tenir jusqu'au relâchement, quoi que le curseur survole (même défaut à chercher pour toutes les fenêtres déplaçables).
4. **« Docking n'a pas les bonnes fenêtres »** : compare la page Docking du CID et la fenêtre Docking aux figures de la notice (ch. 12, UG 12-1 à 12-9 ; figures vues avec `recadrer.py`) : contenu, ordre, libellés, présentation ; corrige ce qui diffère et liste ce que Pytheas ne mesure pas.
5. **« Route editor n'est pas bon, il n'est pas codé ? »** : compare Edit Route et la Route Editor Table aux figures de la notice (ch. 8, UG 8-1 et suivantes) : disposition, champs, colonnes, commandes, comportement à la souris. Corrige les écarts ; ce qui reste non fait (voir écarts de l'étape 3) : listé clairement.
6. **Look-Ahead et silence** : ETDEL demande si l'on peut désactiver le Look-Ahead ou avoir un mode silence. Vérifie que Look-Ahead à 0 (Danger Settings) et la sourdine (bouton haut-parleur, Mute Settings, Unlimited) marchent et sont trouvables ; dis ce que la notice permet (Safety Checking désactivable ou non) et fais-le si elle le permet.

## Vérification
Import Godot sans erreur ; lancements en rôle `ecdis` sans « SCRIPT ERROR » ; pour chaque point, le parcours à la souris rejoué par des événements d'entrée simulés (pas par un appel direct de fonction) et une capture dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\essai1\`.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement. ETDEL essaie peut-être Phileas depuis ce chantier pendant ton travail : ne lance rien qui ouvre une fenêtre sur son écran, n'arrête aucun processus que tu n'as pas lancé.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_ecdis_essai1.md`, rendu aussi en réponse, court : pour chaque point, cause, correction, vérification ; questions avec leur défaut.
