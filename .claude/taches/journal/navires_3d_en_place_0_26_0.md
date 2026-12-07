<!-- ETDEL © 2026 — compte rendu de la tâche navires_3d_en_place_0_26_0 (agent rendu3d), 12/11/2026 -->
# Navires de la vue 3D mis à jour en place (aucun commit)

## Fichiers (dépôt Phileas)
- `poste/passerelle_3d.gd`, `afficher_navires` : un navire de même nom, même modèle et même niveau de rendu garde son nœud. Pour le navire joué, cela comprend sa timonerie, son poste et son regard. Si sa livrée a changé, il est repeint en place avec `Navire3D.repeindre`. Sinon il est reconstruit. Les absents sont libérés, avec leur sillage (`_sillages.oublier`, sans quoi le sillage restait figé à sa dernière place). `_interieur` est remis à null quand le navire joué est libéré. Fonction `_garder` ajoutée.
- `poste/passerelle_3d.gd`, `afficher_zone` : le serveur renvoie `zone` avec `navires` à chaque changement du trafic en direct. La même zone (même nom, même `complete`, même empreinte du paquet) garde maintenant son décor. Avant, le décor simple était refait à chaque fois, soit 1,6 s de vue gelée par changement. Le corps de l'ancienne fonction devient `_construire_zone`, que garde aussi `_charger_index_decor` (reconstruction forcée après l'index des tuiles).
- `poste/carte_2d.gd`, `afficher_zone` : même règle. La carte et la mini-carte refaisaient leur préparation à chaque renvoi de la zone (44 ms chacune).

## Choix
- Quand le réglage « modèles téléchargés » change, tous les navires sont refaits (`_modeles_tiers` garde le dernier état), parce que `poste.choisir_modeles_tiers` s'appuie sur `afficher_navires` pour la reconstruction.
- Un niveau de rendu changé à chaud fait reconstruire le navire au message `navires` suivant, comme avant.
- Le navire joué devenu un autre navire, ou l'inverse, est reconstruit : l'intérieur de la timonerie n'existe que sur le navire joué.

## Vérifications
- `godot --headless --path Phileas --import` : 0 erreur, avant et après la modification de `carte_2d.gd`.
- Serveur réel lancé avec `--scenario essai_eflexer_petits_fonds.toml --zone essai --pause --cle-fichier … --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea`, puis arrêté.
- Un script d'essai temporaire faisait tourner le poste réel (rôle `vue3d`, navire `propre`) et un client instructeur. Il a passé ces étapes : ajout d'un chalutier en direct (`rouge_breton`), livrée `jaune_bleu`, livrée du navire joué `vert_insulaire` (acceptée par le serveur), retrait, puis bascule des modèles téléchargés. Résultat : 22 contrôles OK, 0 échec, sans écran puis en fenêtre.
  - Le nœud du navire joué et celui de sa timonerie restent les mêmes objets, avec le même poste et le même regard.
  - Le chalutier repeint garde son nœud.
  - Le nœud du chalutier retiré est libéré et son sillage oublié.
  - La bascule des modèles téléchargés refait le navire joué.
- Cabine `vue3d` réelle sans écran contre le même serveur pendant ces changements (`--quitter-apres`, deux fois) : 0 « SCRIPT ERROR ». Bilan : `erreurs=0`, 452 puis 401 états.
- Plus longue image à chaque changement, en fenêtre (au repos : 17 ms) :

  | Changement | Avant correction | Après |
  |---|---|---|
  | Ajout | ≈ 1 900 ms | 90 ms |
  | Livrée | ≈ 1 900 ms | 100 ms |
  | Livrée du navire joué | ≈ 1 900 ms | 69 ms |
  | Retrait | ≈ 1 900 ms | 68 ms |

  Coût mesuré de `repeindre` : 18 ms pour le chalutier, 58 ms pour l'E-Flexer avec timonerie.
- Captures regardées, dans `D:\CLAUDE_CODE\_SIMU\captures\trafic_0_26_0\` (fenêtre qui se ferme seule) :
  - `05_livree_avant.png` : chalutier coque rouge, vu de la timonerie.
  - `06_livree_apres.png` : même chalutier à la même place, coque jaune et liston bleu, même montant de vitre au même endroit.
- Fichiers temporaires effacés.

## Hors de mon périmètre
1. Il reste environ 50 ms de vue figée à chaque changement du trafic, en dehors de la 3D. Je l'attribue au client réseau, qui relit à chaque fois les messages `zone`, `navires` et `salle` (`_sur_navires` compte pour 8 ms). Ce chiffre est déduit par différence et n'a pas été mesuré seul. Deux remèdes possibles, à décider par l'agent principal :
   - côté client (`reseau/client_pytheas.gd`, agent interface) : ne pas relire une ligne `zone` identique à la précédente ;
   - côté serveur : ne pas renvoyer `zone` quand elle n'a pas changé.
2. `poste.gd::_sur_navires` (interface) rappelle à chaque changement du trafic `commandes.afficher_navire` (`_oublier_session`) et `onglet_feux.afficher_navire` (`_voulus.clear()`) pour le même navire. Je n'ai rien vu de visible, mais c'est à vérifier par l'agent interface.
3. `instructeur/carte_marine/carte_marine.gd::afficher_zone` relance `_preparer()` à chaque renvoi de la zone. Les cellules sont déjà en cache, mais les aplats sont refaits. Non mesuré, non modifié.

## Non vérifié
- Le repeint d'un navire sur modèle tiers (aucun n'est installé pour ces modèles).
- Le renvoi d'une zone à paquet (Le Havre) : le test n'a porté que sur la zone d'essai synthétique, sans paquet.
- L'aspect au niveau de rendu standard ou élevé : essais faits au niveau compatibilité.
