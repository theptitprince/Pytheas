# Rapport — instructeur 0.30.0 (Instructeur et cabines), Phileas

## Lignes de l'À faire 0.30.0

### docs/50_postes.md
| Ligne | État |
|---|---|
| Place pour la carte, colonne Environnement repliable | Fait. Polices du poste 12/11 px (14/12 avant), panneau de droite 330 px (430 avant), colonne d'environnement 230 px (270 avant) ; à 1 600 × 900 et 100 %, la carte passe de 855 à 955 px. La colonne Environnement se repliait déjà (onglet vertical). |
| Traits S-57 de 1 à 2 px, comparés au raster | Déjà 1 à 1,25 px (2 px pour l'isobathe de sécurité, retirée au poste) ; la comparaison avec le raster SHOM revient à ETDEL. |
| Ni jour, ni crépuscule, ni nuit ; mètres sous 0,1 mille ; four shades sans profondeur de sécurité | Fait. Choix de palette retiré (crépuscule, seule) ; « Sécurité » remplacée par trois seuils de teintes (2 / 10 / 20 m), sans isobathe renforcée ni sondes marquées ; échelle graphique, distance au curseur, routes et élastique du trafic en mètres sous 0,1 mille (le rayon de giration reste en milles ; ECDIS et tout-en-un inchangés). |
| Regard des vues 3D | Côté client fait (`instructeur/regards_vues.gd` : secteur du champ vu, au cap du navire). **Le serveur ne relaie pas encore `vue` au poste instructeur** (voir « Serveur »). |
| « Vérité du serveur » raccourci ; aucun texte sur la vue 3D | Bandeau : « Vérité du serveur » ; sur la carte, la seule mention « Ne pas utiliser pour la navigation » (retirée de la légende des champs et du panneau Environnement ; ajoutée sur la carte simple, qui n'en avait pas). Texte de la vue 3D : il vient des **textures d'écran des consoles du modèle de timonerie tiers** (« Dover Straits », « SS Minnow », « AIS », vu sur `role_vue3d.png`), hors périmètre (modèles importés). |
| Mode labo : vecteurs d'efforts et courbes en direct | Fait (`instructeur/environnement/efforts_modules.gd`), page Environnement, « Efforts par module » : vecteurs X, Y de chaque module sur le navire choisi (échelle commune écrite), courbes X, Y, N sur 120 s de simulation. Cadence : celle du message `champs` (2 s). |
| Trafic : mode armé, point refusé, navire invalide | Mode armé visible (bouton allumé, texte « Clic sur la carte — Échap : annuler », silhouette au curseur déjà présente) ; armé jusqu'à l'accusé, un point refusé garde le mode armé et laisse son motif sous le bouton ; un seul ajout en vol à la fois. Création et placement à revalider avec ETDEL. « Navire invalide ne bloque pas la préparation » : côté serveur. |
| Suppression d'un scénario enregistré | Non fait : le protocole n'a pas l'action (serveur). |
| Créateur de cabine | Créer et nommer : fait (« Nouvelle cabine », Créer : disposition vide envoyée ; la liste n'impose plus Cabine 1 à 4, ni au configurateur ni dans « Cabine » du navire, qui lit les cabines du serveur ; « Cabine 1 » seulement sur un serveur neuf). Renommer, supprimer une cabine : serveur. Suppression d'un écran depuis le plan : clic droit sur l'écran → « Retirer l'écran » ou « Supprimer la place ». Magnétisme réglable : fait (0 à 30 cm, 5 cm par défaut, ESTIME : coin contre coin). Plusieurs écrans en une fenêtre, taille de la fenêtre, une sortie son par cabine, interrupteur par copie : protocole et serveur. Taille physique : la taille de l'image de la place (largeur, hauteur en m) est la saisie à la main ; la taille donnée par Windows reste à 0 (le code ne la lit que sur Android). Doublons d'appareils : déjà possibles (même rôle sur deux places). Répartition par PC : écrans déjà listés par cabine puis par PC. |
| Prise de commande à valider | Essai d'ETDEL. |
| Vue 3D (plein écran, plusieurs vues, hauteur d'œil) | Hors périmètre (`poste/vue3d/`), voir plus bas. |
| Android : pages mises à l'échelle | Le code les met déjà à l'échelle (`socle/android.gd`) ; vérifié en simulation (PHILEAS_DENSITE=1,31, 540 × 1 170). Défauts vus : sur un téléphone en portrait, la façade du FE-700 tient en largeur, touches d'environ 24 px (sous les 40 px visés) ; titre d'onglet « ECHO SOUNDER » coupé en tactile. Non corrigé : faut-il un appareil en paysage seul sur téléphone ? (question pour ETDEL). APK : non (JDK et SDK absents). |
| Essais réels jamais faits | Pour ETDEL, voir plus bas. |
| Adresse saisie une fois, mémorisée partout | Fait : une fenêtre lancée sans `--serveur` ni `--port-tcp` reprend l'adresse saisie à l'accueil (même `user://` pour Phileas Vue et Phileas Instruments), écran de cabine (`--configuration`) compris. |
| Bandeau « navire figé » : texte entier en infobulle | Fait, cause à l'endroit partagé : les libellés souples du bandeau (`socle/bandeau_souple.gd`) avaient une infobulle mais ignoraient la souris (Label) ; vaut pour la cabine et le poste instructeur. |
| ECDIS provisoire sur S-57, OpenCPN | Exclu (attend le monde). |

### docs/20_instruments.md
| Ligne | État |
|---|---|
| OpenCPN, ECDIS provisoire | Exclus (attendent le monde). |
| Un interrupteur par appareil, onglet et copie | Non fait : le message `afficheur` ne connaît que l'instrument (protocole et serveur). |
| Afficheurs éteints à la création, rien gardé d'une séance à l'autre | L'onglet ECHO SOUNDER est supprimé du code (fusion dans le FE-700 en cours, autre tâche). Corrigé : l'interrupteur local des appareils (`sous_tension`) n'est plus gardé dans `user://appareils.cfg` ; le RD-50, seul à avoir un PWR local, s'ouvre éteint. NAVIPILOT, automate et NL95 (sans interrupteur) restent allumés. Les afficheurs liés à un instrument partent allumés : défaut du serveur. |
| Essais du prédicteur | Faits par un script temporaire sur `socle/predicteur_ecdis.gd` : r = 0 vecteur droit, demi-tour Δx = 0 et Δy = 2u/r, continuité en r = 0, dérive, symétrie bâbord-tribord, navire stoppé immobile : 6/6 bons. |

### Hors À faire
- FE-700, échelle à 5 m : « 0 1 3 4 5 » (quarts 1,25 / 2,5 / 3,75 arrondis) → graduée au mètre « 0 1 2 3 4 5 » quand le quart n'est pas entier (écho et HISTORY).

## Fichiers (Phileas)
- `instructeur/instructeur.gd` : polices, largeurs, titre « Vérité du serveur », seuils de teintes, mention de la carte simple, mètres, liste des cabines du serveur, regards.
- `instructeur/regards_vues.gd` (nouveau) ; `instructeur/environnement/efforts_modules.gd` (nouveau).
- `instructeur/carte_marine/carte_marine.gd` : `securite_marquee`, setters des seuils (palettes et sécurité gardées : la question 6 du document 20 les prévoit pour l'ECDIS).
- `instructeur/configurateur/configurateur.gd`, `plan_cabine.gd` : créer une cabine, magnétisme, menu du clic droit.
- `instructeur/environnement/panneau_environnement.gd`, `legende_champs.gd` : vecteurs et courbes, mentions retirées.
- `instructeur/pnj/panneau_pnj.gd`, `route_pnj.gd`, `trace_routes.gd` : mode armé, refus, mètres.
- `poste/carte_2d.gd` (`metres_sous_dixieme`), `poste/environnement.gd` (`largeur_contenu`), `socle/unites.gd` (`texte_distance_instructeur`), `socle/bandeau_souple.gd` (infobulle).
- `poste/arguments.gd`, `poste/accueil.gd`, `poste/poste.gd` : adresse gardée reprise.
- `poste/appareils/appareil.gd`, `appareil_rd50.gd`, `appareil_fe700.gd`.
- `instructeur/configurateur/modele_cabine.gd` : non touché par moi (modifié par une autre tâche).

## Ce qui demande le serveur ou le protocole (non fait)
1. **Regard des vues 3D** : `reseau.py::_vue` relaie à la seule cabine ; ajouter au relais les sessions `ROLE_INSTRUCTEUR` (question 6, défaut). Le client est prêt (`client.vue_recue`).
2. **Suppression d'un scénario enregistré** : `ACTIONS_SCENARIO` + `supprimer` (nom ; refus pour la bibliothèque), dans `protocole.py`, `protocole.gd` et la salle ; bouton à ajouter au poste ensuite.
3. **Renommer, supprimer une cabine** : actions du configurateur `renommer_cabine` (cabine, nouveau_nom) et `supprimer_cabine` (cabine), refusées monde chargé ; la préparation (`navires[].cabine`) suit.
4. **Plusieurs écrans en une fenêtre** : une place = une fenêtre, avec ses écrans physiques (liste d'identifiants ou colonnes × lignes) ; la fenêtre Phileas couvre leurs rectangles (`DisplayServer.screen_get_position/size`) ; les vues d'un écran de vue en panorama (`--panorama`) ; le serveur refuse aujourd'hui un même écran deux fois dans une cabine.
5. **Taille de la fenêtre** à l'instructeur : champs `fenetre_largeur`, `fenetre_hauteur` du message `ecran` (et du message `cabines`) ; la taille physique de Windows n'est pas lue (`ecran_configuration.gd` : Android seulement).
6. **Une sortie son par cabine** : champ `son` (booléen) de la place, une seule par cabine, relayé dans l'affectation ; Phileas coupe le son des autres fenêtres.
7. **Interrupteur par appareil, onglet et copie** : `afficheur` avec une clé de copie (rôle et fenêtre), tenue par navire et par copie, journalisée ; l'information n'est perdue que si toutes les copies d'un instrument sont éteintes.
8. **Afficheurs éteints à la création de la cabine** : le serveur publie aujourd'hui « allumé » par défaut (`afficheurs` absent).
9. **Un navire invalide ne bloque pas la préparation** : le message `preparation` est refusé en bloc ; accepter le reste et marquer le navire fautif.
10. **Courbes « en direct »** : efforts publiés toutes les 2 s (`PERIODE_CHAMPS`) ; pour de vraies courbes, les publier plus souvent au poste instructeur (au moins 2 Hz, en labo).
11. **Écran annoncé** : le numéro d'écran du configurateur est celui de Godot (0 pour le premier) ; l'écran de configuration affiche +1 : à aligner.

## Vue 3D (poste/vue3d/, hors périmètre) : ce qu'il faudrait
- Plein écran qu'on quitte (F11 et Échap, fenêtres secondaires du panorama comprises : chaque `Window` reçoit la même bascule).
- Plusieurs vues côte à côte : chercher le plantage au dézoom (champ porté à la limite de la caméra ou frustum décentré dégénéré quand `gauche` approche `droite`).
- Hauteur d'œil réglable dans la vue (1,70 m par défaut, document 40) : touches ou molette avec Maj, envoyée avec le point de vue.
- Texte vu sur la vue 3D : textures d'écran des consoles du modèle tiers ; les remplacer par un écran noir ou éteint à l'import (`importer_modele --consoles`).

## Essais à faire par ETDEL
- Cabine sur plusieurs écrans physiques : choix de l'écran (`--ecran`), plein écran, et fenêtre sur plusieurs écrans quand elle existera.
- Gestes du configurateur au vrai pointeur : glisser, magnétisme (5 cm vous convient-il ?), clic droit (menu), molette, création de cabine.
- Relance d'une fenêtre Phileas Vue quand la bascule en simulation change son moteur de rendu.
- Prise de commande organe par organe (§ 11.12, question 3).
- Trafic : création, placement, route, refus d'un point (le blocage signalé n'a pas été reproduit).
- Android sur un vrai appareil (APK à refaire quand JDK et SDK seront là) ; FE-700 en portrait sur téléphone.
- Carte S-57 du poste contre le raster SHOM (épaisseur des traits).

## Vérification
- `godot --headless --path Phileas --import` : 0 erreur.
- Serveur réel (`--port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier`), en cours puis en `--labo`, et un serveur `--preparation` (enregistrements dans le dossier temporaire) : poste instructeur (Exercice, Cabines), tout-en-un, conning, fe700, rd50, vue3d, rd50+fe700+navipilot+zoellner, conning et fe700 en téléphone simulé : 0 « SCRIPT ERROR » (une erreur de nom `n` dans le FE-700, introduite par moi, vue puis corrigée).
- Script temporaire sur le serveur en préparation, deux écrans annoncés : cabine « Passerelle B » créée et listée aussi pour le navire ; écran déplacé à 3 cm d'un autre → joint (écart 3e-8 m) ; place supprimée.
- Labo : 10 modules publiés, vecteurs et 5 points de courbe après 13 s.

## Captures (`captures/instructeur_0_30_0/`)
- `avant_exercice.png`, `avant_cabines.png` ; `apres_exercice.png`, `apres_cabines.png` (monde chargé : figé), `apres_cabines_preparation.png`, `apres_labo_efforts.png` ; `role_*.png`, `telephone_*.png`.
- Ce qui ne va pas : sondes de la zone d'essai qui se chevauchent (« 100100 ») ; légende des champs qui frôle l'échelle graphique en bas à gauche ; légende des courbes coupée à droite quand il y a beaucoup de modules ; courbes d'abord tassées à droite (fenêtre de 120 s) ; adresse des cabines du bandeau toujours en 17 px (voulu en 0.15.1) ; FE-700 petit sur téléphone en portrait ; « ECHO SOUNDER » coupé en tactile.

## Doutes
- `enregistrements/cabines/etat.json` de Pytheas a été réécrit (vide) à 11:20, sans session à moi sur ce serveur à ce moment-là : sans doute une autre session.
- Le DS-80 garde ses totalisateurs de distance dans `user://appareils.cfg` d'une séance à l'autre : réglage de l'appareil ou « rien gardé » ? Laissé tel quel.
- Fichiers partagés avec d'autres tâches en cours (`poste.gd`, `unites.gd`, `appareil*.gd`) : modifiés par petites retouches ciblées, à relire au moment de la fusion.

## Références
### Documents utilisés
- `docs/00_cadre.md`, `docs/90_organisation.md`, `docs/50_postes.md` (§ 10.2, § 11, À faire 0.30.0, questions 1, 3, 6), `docs/20_instruments.md` (§ 6.4, § 6.5, § 6.8, À faire 0.30.0, question 6).
- `.claude/taches/brief_corrections.md`, `.claude/taches/instructeur_0_30_0.md`.
- `captures/appareils_0_31_0/fe700.png`.
### Documents utiles
- `pytheas/serveur/reseau.py` (`_vue`), `pytheas/serveur/cabines.py`, `pytheas/serveur/publication_champs.py`, `pytheas/commun/protocole.py`.
