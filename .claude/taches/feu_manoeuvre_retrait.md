Tâche (agent principal, changement d'interface : liste des feux publiée) : retrait du feu de manœuvre (RIPAM r. 34 b, facultatif), décision d'ETDEL du 14/11/2026. Aucun navire ne le porte plus ; le sifflet ne commande plus aucun feu.

Pytheas :
- `pytheas/serveur/feux_navire.py` : entrée `manoeuvre` de FEUX et sa position retirées, en-tête mis à jour. Les feux d'un navire de 50 m et plus passent de 13 à 12 ; `ponts` prend le bit 11 (était 12).
- `pytheas/outils/importer_modele.py` (`feux_sur_mats`) : place `manoeuvre` retirée. Les manifestes des modèles reçus gardent leur point `manoeuvre`, ignoré par Phileas (aucun support ajouté pour lui) ; il disparaîtra à la prochaine importation.
- Rejeu : pas de compatibilité avec les sessions antérieures (ETDEL, 14/11/2026 : on s'en moque en phase d'essai ; règle au § 4.8 du document 00).
- Tests touchés par la liste des feux ; `PROTOCOLE_RESEAU.md` (historique), `CHANGELOG.md` (En cours).

Phileas :
- `poste/conning/onglet_feux.gd`, `poste/appareils/appareil_nl95.gd` : tout ce qui traite le feu de manœuvre (constante, exceptions, place au mât, libellé MAN).
- `navires3d/modele_navire_3d.gd`, `navires3d/navire_3d.gd`, `navires3d/gabarits.gd`, `poste/passerelle_3d.gd`, `poste/poste.gd` : feu allumé par le sifflet et suivi des sons pour lui retirés (la vue 3D ne reçoit plus le message `son` pour un feu) ; lanterne du modèle généré retirée.
- Commentaires de `appareil_zoellner.gd` et `onglet_signaux.gd`.

Consignes : `docs/50_postes.md` § 9 (vue 3D) et § 11.9, `docs/40_navires.md` § 8.7 (modèle généré).

Vérifications : tests Pytheas (rapides) ; Godot `--import` et `--check-only` sans erreur ; Phileas sans écran sur un serveur réel (rôles `feux`, `nl95`, `zoellner`, `vue3d`, `tout_en_un`) : 0 « SCRIPT ERROR » ; captures de LIGHTS et du NL95 dans `captures\feu_manoeuvre\`. Commits Pytheas et Phileas après contrôle, sans push.

Ce qui change pour ETDEL : plus de lanterne au-dessus du feu de mât avant ni d'éclat pendant les sons ; LIGHTS et le NL95 n'ont plus le feu sur le schéma du mât.
