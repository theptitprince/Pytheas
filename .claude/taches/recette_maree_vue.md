<!-- ETDEL © 2026 — tâche de recette : marée lue par la vue 3D de tout_en_un contre vue3d -->
Tu tournes sans personne pour te répondre. Lis d'abord `.claude\taches\recette_commun.md` (règles ; copies à jour : Pytheas `chantiers\recette` cb018fc = `main`, Phileas `chantiers\recette_phileas` d4be821 = `main`, déjà importée ; `monde\manche` remis au fichier distribué), puis `journal\recette_a3.md` (réserve 4). Ports : 47970/47971. **Rien n'est codé.**

## Question à trancher
Deux affirmations s'opposent :
- (a) la vue 3D de `tout_en_un --passerelle` reste dessinée à la marée 0 toute la séance : le flux `etat` ne porte pas la marée, la vue ne la lit que dans `monde.navires[].maree` (`poste\vue3d\passerelle_3d.gd` l. 69 et 922) ;
- (b) recette A3 : « 0,00 m au premier état, rattrapé en 2 s » (repli `_zone.maree` l. 896-898, `DUREE_MAREE` l. 151).

## Essai
Serveur réel de la copie sur `manche`, à **pleine mer de vive-eau** au Havre (choisis `--debut` ou le réglage de marée du scénario pour être à PM d'un fort coefficient ; donne la hauteur attendue au navire). Navire joué à quai ou près d'un quai, pour que la hauteur de l'eau au quai se voie. Successivement, chacune seule avec le serveur : `tout_en_un` en passerelle, `tout_en_un` en carte (vue 3D ou ce qu'elle montre de la marée), `vue3d`. Pour chacune : marée lue par la vue à 5 s, 30 s et 120 s (journal Godot ou valeur lue par un `--script` pilote hors dépôt qui interroge le nœud de la vue, sans modifier le dépôt), et une capture vers 30 s au même cadrage (hauteur de l'eau au quai), dans `captures\recette_main\` préfixe `mv_`.

## Rendu
Lequel de (a) ou (b) est vrai, chiffres à l'appui ; la cause dans le code (fichier:ligne, chemin de la valeur de marée de la publication serveur à la vue pour chaque rôle) ; la plus petite correction (description, fichiers, lignes ; non codée). Journal : `journal\recette_maree_vue.md`. Compte rendu court au retour.
