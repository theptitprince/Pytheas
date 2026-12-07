<!-- ETDEL © 2026 — compte rendu de la tâche trafic_instructeur_0_26_0 (agent instructeur), 12/11/2026 -->
# Statut et livrée du trafic au poste instructeur, raccord Phileas (aucun commit)

## Fichiers (dépôt Phileas)
- `reseau/protocole.gd` : `ACTION_LIVREE`, `ACTIONS_PNJ` (avec `livree`), `STATUTS_TRAFIC` ; formes canoniques : `statut` de `preparation.navires[]` (refusé avec une cabine), de `pnj.navire`, d'un point de route (absent quand il est null) et de `etat.navires[]` ; action `livree` du message `pnj` (champ `livree`, null pour ajouter et retirer) ; `EtatNavire.statut`, `NavirePrepare.statut` ; `Protocole.pnj(id, action, nom, livree)`.
- `reseau/client_pytheas.gd` : `envoyer_pnj(action, navire, livree := "")`.
- `instructeur/pnj/route_pnj.gd` : libellés des statuts (`LIBELLES_STATUT`, `texte_statut`) ; `copie` garde le statut d'un point ; « → en pêche » ajouté aux réglages du point (liste des points, carte pour la route du navire choisi).
- `instructeur/pnj/editeur_route.gd` : « Statut au passage » du point choisi (« Inchangé » par défaut) ; motif d'un refus en rouge sous « Appliquer », gardé jusqu'à l'envoi suivant, « Annuler » ou un autre navire.
- `instructeur/pnj/panneau_pnj.gd` : statut choisi à l'ajout ; sous la liste, ligne du navire choisi : livrée (« Livrée du modèle », « Au hasard », livrées du modèle : message `pnj livree`, en préparation et en direct) et statut (préparation : changé par le poste ; en cours : statut en vigueur, grisé) ; liste : statut (en vigueur en cours, au départ en préparation) et livrée ; navire invalide de la préparation en rouge, motif en infobulle ; « Refusé : » remplace « Point refusé : » (le refus peut venir du statut).
- `instructeur/instructeur.gd` : la copie de la préparation garde le statut (retiré quand le navire prend une cabine) ; `_changer_statut` (message `preparation`).
- `navires3d/navire_3d.gd` : `Navire3D.repeindre(modele, description)` : le modèle est refait par l'atelier avec la livrée nouvelle, ses maillages échangés dans les instances existantes (les couleurs sont aux sommets), coque et façades repeintes ; nœud, pose, feux, marques, timonerie intérieure, modèle tiers gardés. `_livree` et `_peindre` sortis de `construire` et `_materiaux` ; options de construction gardées en méta du modèle. `navires3d/livree.gd` : inchangé.

## Écrans (`D:\CLAUDE_CODE\_SIMU\captures\trafic_0_26_0\`, regardés)
- `01_preparation.png` : chalutier ajouté « Au mouillage », passé « Non maître de sa manœuvre » en préparation, livrée « Rouge breton », route de 2 points (« 1 090° 0,27 M → en pêche » dans la liste, « en pêche » au point sur la carte) ; refus d'un ferry « En pêche » en clair sous « Placer sur la carte ».
- `02_refus_ajout.png` : même refus en direct, mode armé gardé.
- `03_refus_route.png` : route du ferry refusée (pêche au point 1), motif sous « Appliquer », statut en vigueur « Capacité de manœuvre restreinte » grisé.
- `04_en_cours.png` : le chalutier a passé son point 1 : statut en vigueur « En pêche » (vérité), grisé.

## Vérifications
- `.venv/Scripts/python.exe -m pytest tests -q -m "not lent"` (Pytheas) : 2 336 réussis, 29 désélectionnés, 4 xfail ; `test_constantes_communes_identiques` repasse.
- `godot --headless --path Phileas --import` : 0 erreur ; scripts modifiés chargés sans erreur.
- Trames d'exemple lues par `protocole.gd` (script temporaire) : 190 valides égales à leur `lu`, 228 invalides refusées.
- Serveur réel (`--preparation essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea`), poste instructeur réel piloté par un script temporaire, sans écran puis en fenêtre qui se ferme seule : 0 « SCRIPT ERROR ». Ajout avec statut, statut changé en préparation, route avec statut au passage, livrée changée (préparation et en direct), lancement, ×20 : le chalutier passe de `non_maitre` à `peche` au point 1 (statut publié) ; refus d'ajout et de route en clair.
- `repeindre` (script temporaire, chalutier) : nœud et ses 8 enfants gardés, couleurs des sommets et couleur de coque changées, 32 ms.
- Fichiers temporaires et serveurs d'essai effacés ou arrêtés.

## Choix
- Statut au départ modifiable en préparation sur un navire existant (la préparation est la situation de départ) ; jamais en cours (§ 9.3).
- « Au hasard » sur le navire choisi : le serveur peut tirer la livrée par défaut (`""`, « Livrée du modèle ») : c'est son tirage.
- Le statut au passage reste au point dans la liste et sur la carte (route du navire choisi) ; aucun symbole de plus.

## Hors de mon périmètre
1. **Vue 3D, `poste/passerelle_3d.gd::afficher_navires`** (rendu3d ou principal) : à chaque message `navires`, tous les navires et le navire joué sont recréés ; le serveur en envoie un après chaque changement du trafic en direct. À faire : garder `_autres[nom]` (et `_modele`) quand la description nouvelle a le même `nom` et le même `modele`, appeler `Navire3D.repeindre(modele, description)` si `modele.description.livree != description.livree`, ne construire que les nouveaux, libérer les absents. Sans ce raccord, la livrée change en cabine par recréation, pas en place.
2. Serveur (scenarios), vus une fois : un navire ajouté pendant un exercice lancé et pas encore déclenché est publié dans `etat` sans statut (`""`) ; en préparation, `pnj ajouter` d'un navire « en pêche » sans feux de pêche est refusé en bloc, alors que la préparation l'aurait gardé avec son motif (`PROTOCOLE_RESEAU.md`, `preparation`) : à accorder ?
3. `docs/50_postes.md` § 10.2 (principal) : statut au départ modifiable en préparation, livrée et statut du navire choisi, statut au passage dans l'éditeur de route.

## À essayer par ETDEL
- Page « Trafic et routes » au vrai pointeur : statut à l'ajout, sur le navire choisi, au point de route ; livrée changée en place.
- Feux, marques et AIS de chaque statut en cabine (vue 3D, FA-170).
- Livrée changée en direct vue d'une cabine, après le raccord du point 1.

## Questions ouvertes (avec leur défaut)
1. Statut au départ changé en préparation sur un navire existant : défaut, oui.
2. Ligne de la liste du trafic coupée par les titres longs (statut et livrée en infobulle et sur la ligne du navire choisi) : défaut, laissée ainsi.

Non vérifié : le repeint en place dans une cabine (non raccordé, point 1).
