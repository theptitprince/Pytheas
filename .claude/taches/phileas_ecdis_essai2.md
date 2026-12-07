<!-- ETDEL © 2026 — tâche : Phileas ECDIS, corrections après le deuxième essai d'ETDEL (CID, Docking, création de route) -->
Tâche (agent interface), suite des tâches `phileas_ecdis_*.md` : même chantier Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis_phileas` (branche `chantier/ecdis`, dernier commit 15ed713), même périmètre (`poste/ecdis/`), mêmes règles. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix.

**Deuxième essai d'ETDEL (15/11/2026)**, ses remarques telles quelles :
- « Pourquoi c'est dans Sea qu'on a les visualisations du vent et non dans Environment ? »
- « Pour moi, la fenêtre Docking (et l'onglet aussi) avaient quelque chose comme l'image jointe » : silhouette du navire vue de dessus (étrave en pointe, arrière carré), trois cases de vitesse posées dans la coque : en haut la vitesse transversale à l'avant, au milieu la vitesse longitudinale avec une flèche (vers l'avant ou l'arrière), en bas la vitesse transversale à l'arrière ; valeurs grandes, unité « kn » petite à côté.
- « Le HUD True Wind, s'il est posé trop haut dans la fenêtre, ne peut plus être déplacé (la bande grise n'apparaît plus). »
- « Dans l'ensemble, les onglets sont un peu décevants par leur contenu. »
- « Je ne vois toujours pas comment créer de route… ou alors ça ne marche pas. »

## Ce qui est voulu
1. **Pages du CID** (Default, Docking, Environment, Route, Sea) et fenêtres du bouton CID : pour chacune, relis le ch. 12 et **regarde les figures** (`recadrer.py`, UG 12-1 à 12-9, et UG 2-7 pour l'écran complet) ; reproduis-en le contenu et la présentation graphique (cadrans, roses de vent, silhouettes, historique de profondeur, barres…), pas seulement des lignes de valeurs. Mets chaque grandeur sur la page où la notice la met ; si la notice met le vent sur Environment, il y va. Ce que Pytheas ne mesure pas : la place reste, valeur en tirets comme la notice (« donnée sans source »), listé dans le rapport. Les pages doivent être riches et lisibles comme sur l'appareil réel, au style a1088d2.
2. **Docking** (page et fenêtre) : la silhouette d'ETDEL décrite plus haut, avec les vitesses mesurées (loch Doppler : avant, arrière, longitudinale ; signes et flèches de la notice pour le sens), complétée de ce que la figure Docking de la notice montre en plus (ROT, cap…). La demande d'ETDEL prime sur la figure si elles diffèrent.
3. **HUD et fenêtres hors d'atteinte** : un HUD ou une fenêtre ne peut pas être posé de façon que sa barre de prise sorte de la zone utile (sous l'Upper Toolbar, hors de l'écran, sous la Lower Toolbar) ; borne la position au glisser et au chargement des réglages gardés (une position déjà gardée hors d'atteinte est ramenée).
4. **Créer une route** : refais le parcours d'un utilisateur qui ne connaît pas le code, depuis Show Menu, en suivant la notice (ch. 8, UG 8-1 à 8-10 : New Route, ajout des points au clic sur la carte ou au clic droit, Save). Trouve pourquoi ETDEL n'y arrive pas (commande introuvable, mode d'édition non armé, clic gauche sans effet, nom à saisir d'abord…) et corrige pour que la création se fasse comme sur l'appareil. Écris dans le rapport le parcours exact, en quelques lignes, pour ETDEL.

## Vérification
Import Godot sans erreur ; lancements en rôle `ecdis` sans « SCRIPT ERROR », ouverture de toutes les fenêtres une à une ; parcours à la souris rejoués par événements simulés (création d'une route de trois points de bout en bout, HUD lâché tout en haut puis repris) ; captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\essai2\`, chaque page du CID à côté de sa figure de la notice.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; libellés à bord en anglais ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement. ETDEL essaie Phileas depuis ce chantier pendant ton travail : rien qui ouvre une fenêtre sur son écran, n'arrête aucun processus que tu n'as pas lancé, ne touche pas au serveur qu'il a lancé (port 47300) : lance le tien sur un autre port.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_ecdis_essai2.md`, rendu aussi en réponse, court : pour chaque point, cause, correction, vérification ; parcours de création de route pour ETDEL ; questions avec leur défaut.
