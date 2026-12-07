<!-- ETDEL © 2026 — tâche : préparation d'un exercice, clic qui choisit un navire et glissé qui le déplace -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Agent : `instructeur`. Lis ta définition, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, dans `docs/50_postes.md` le § 10.2 et l'« À faire » 0.31.0 (ligne « Préparation d'un exercice, gestes sur la carte ») ; dans `.claude\taches\journal\trafic_verification.md`, les constats 4 et 5 (clic simple qui déplace, modes armés), pour le contexte seulement.

## Demande d'ETDEL (17/11/2026)
« Dans la création d'un exo, j'aimerais que cliquer sur un navire le sélectionne ; et pour déplacer un navire, il faut le garder cliqué dessus pour le déplacer. » Confirmé par lui : cela vaut pour les navires joués et pour ceux du trafic.

## Comportement voulu, en préparation seulement
- **Clic sur un navire de la carte** : il devient le navire choisi (même effet que de le choisir dans sa liste) ; si sa page n'est pas affichée (navire joué alors que la page « Trafic et routes » est ouverte, ou l'inverse), la page qui le règle s'affiche.
- **Glissé** : bouton gauche enfoncé sur un navire, puis déplacement de plus de quelques pixels : le navire suit le pointeur ; au relâchement, sa position part au serveur (une seule fois, au relâchement), qui la valide comme aujourd'hui (à terre, contact : mêmes refus et mêmes motifs). Cap et vitesse inchangés.
- **Clic simple sur la carte, hors d'un navire** : ne déplace plus aucun navire.
- **Modes armés** (« Placer sur la carte », « Tracer » une route) : inchangés, leurs clics gardent leur sens ; un glissé ne part pas tant qu'un mode est armé.
- **Zone de prise** : la coque à l'échelle, avec un rayon minimal en pixels quand la carte est dézoomée ; deux navires l'un sur l'autre : le plus proche du pointeur.
- Le déplacement de la carte à la souris (panoramique, zoom) garde ses gestes actuels : dis lesquels et vérifie qu'un glissé parti de l'eau reste un panoramique.
- **Exercice en cours : rien ne change** (le panneau « Déplacer un navire » et ses gestes restent tels quels) ; ne touche pas à ce chemin.

## Travail, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur_phileas` (branche `chantier/instructeur`)
Dans `instructeur/` seulement (`instructeur.gd`, la carte du poste, `pnj/`). La copie porte trois commits du jour (cabines nommées d'office, clé retirée) : ne les défais pas. Avant d'écrire, cherche tous les endroits où un clic sur la carte déplace ou place un navire (vers `instructeur.gd` l. 528 et 1300-1312, `pnj/editeur_route.gd` l. 503-505, la carte) et tous leurs appelants. Le plus petit changement : pas d'option, pas de mode nouveau, pas de refonte de la carte. Le texte d'aide « Clic gauche sur la carte : place le navire choisi » est mis à jour.

Essai court des fonctions touchées (prise d'un navire sous le pointeur, seuil du glissé, clic sans glissé qui ne déplace rien, mode armé prioritaire), rangé avec les `outils/verifier_*.gd`, en `godot --headless` (appelle l'exe de Godot directement) ; import sans erreur de script.

## Hors de la tâche
Les corrections de la vérification du trafic (vitesse tapée sans Entrée, vitesse d'un navire sans route, route hors zone, modes armés ensemble…), l'état « à quai », le déplacement en cours d'exercice.

## Compte rendu
Court : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\clic_glisse_navires.md` : fichiers et lignes, gestes de la carte relevés, vérifications et résultat exact, défauts pris, ce qui reste douteux ; références à la fin.
