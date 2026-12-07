<!-- ETDEL © 2026 — tâche : flèche de sens à côté de la vitesse longitudinale sur les affichages de vitesse du poste -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran (Godot en `--headless` seulement).

Agent : `interface` (lis ta définition `_SIMU\.claude\agents\interface.md`, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, et dans `docs/50_postes.md` le § 11.1, le § 11.9 et, dans l'« À faire » 0.31.0, la liste « Défauts notés par ETDEL à l'essai »).

## Besoin (ETDEL, 17/11/2026)
Sur le conning de la tout-en-un, E-Flexer culant (cap vrai 272,3°, route fond 089,9°, pas −38 %) : « VITESSE FOND 2.7 kn » et « VITESSE SURFACE 2.7 kn », rien ne dit que le navire cule. **Sa décision : une flèche vers l'avant ou vers l'arrière à côté de la vitesse longitudinale, la valeur restant sans signe, comme sur un conning réel et comme le fait déjà l'ECDIS.**

## À faire
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\conning_phileas` (branche `chantier/conning`, depuis `main` 24b2da3 ; copie neuve : `godot --headless --path . --import` une fois). Tu n'écris que là.
1. Relève **tous** les affichages de vitesse longitudinale du poste (panneau de la tout-en-un, onglet CONNING, vue conning, `poste/conning.gd`, `poste/conning/onglet_conduite.gd`, `poste/manoeuvre.gd`, `poste/poste.gd`, `poste/passerelle_3d.gd` s'il en porte) et dis pour chacun ce qu'il montre en marche arrière. Hors périmètre : les appareils Furuno (`poste/appareils/`), le radar et l'ECDIS (ils suivent leur appareil réel), `poste/vue3d/`.
2. Regarde comment l'ECDIS dessine sa flèche de sens (`poste/ecdis/`) et **réutilise** ce dessin ou la même convention ; pas de nouveau composant si un existant convient.
3. Sur chaque affichage relevé : flèche vers l'avant quand la vitesse longitudinale est positive, vers l'arrière quand elle est négative, aucune flèche à vitesse nulle (sous le seuil d'affichage, 0,05 nœud) ; la valeur reste sans signe. Vitesse fond et vitesse surface ont chacune leur flèche, d'après leur propre mesure (elles peuvent différer sous courant). Les vitesses transversales gardent leur présentation actuelle.
4. Règles : le poste ne calcule rien (le signe vient de la mesure déjà reçue, jamais de la vérité) ; rien de plus à l'écran qu'un conning réel (aucun texte, aucune légende) ; libellés de bord en anglais inchangés ; thème sombre.
5. Essai court : un contrôle hors écran (script GDScript sous `--headless`, hors des fichiers suivis par git ou dans le dossier d'outils ignoré) qui vérifie le sens de la flèche pour une vitesse positive, négative et nulle. Si un rendu hors écran est possible sans fenêtre, une capture dans `D:\CLAUDE_CODE\_SIMU\captures\conning_fleche\` ; sinon dis-le.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\conning_fleche_marche_arriere.md` : les affichages relevés (fichier:ligne), ce qui a changé, la commande du contrôle et son résultat, les défauts pris, ce qui reste à voir à l'écran par ETDEL. Court. Termine par une liste de références (documents utilisés, puis utiles).
