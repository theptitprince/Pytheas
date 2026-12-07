<!-- ETDEL © 2026 — tâche : feux éteints le jour, côté vue 3D (balisage, feux à secteurs, d'alignement, phares) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran (Godot en `--headless` seulement).

Agent : `rendu3d` (lis ta définition `_SIMU\.claude\agents\rendu3d.md`, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, dans `docs/50_postes.md` le § 11.2 et l'« À faire » 0.32.0 « Feux éteints le jour », et l'étude `.claude\taches\journal\feux_jour_etude.md` en entier).

## Décision d'ETDEL (17/11/2026)
Les feux du balisage, les feux à secteurs, d'alignement et les phares sont **éteints le jour** et allumés seulement quand le soleil publié (`etat.soleil.hauteur`) est sous **−6°** ; bascule nette, sans hystérésis ; pas d'allumage par visibilité réduite. Les feux de jour ou permanents (`exhibition` du `balisage.json`, S-57 EXCLIT) restent allumés jour et nuit. Lampadaires, fenêtres et feux d'obstacle : inchangés. Feux des navires (joué et trafic) : inchangés ici, le serveur les tient. Aucun champ au protocole.

## À faire
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\feux_jour_phileas` (branche `chantier/feux_jour`, depuis `main` 24b2da3 ; copie neuve : `godot --headless --path . --import` une fois). Tu n'écris que là. Fichiers permis : `socle/feux.gd` (l'agent `interface` et l'orchestrateur te l'accordent pour la constante), `poste/passerelle_3d.gd` (`_animer_feux`, vers 1346-1378), `poste/vue3d/decor_balisage.gd` (lecture de `exhibition`). Aucun autre fichier de `poste/vue3d/` (l'orchestrateur du monde y travaille).
1. Une constante de seuil dans `socle/feux.gd` (−6°, commentaire : décision ETDEL du 17/11/2026, même valeur que `feux_navire.HAUTEUR_COUCHER` du serveur ; écart voulu à l'usage de l'AISM, allumage vers le coucher).
2. `_animer_feux` : un feu de balisage ne s'allume que soleil sous le seuil, sauf s'il est de jour ou permanent. Lis `exhibition` dans `decor_balisage.gd` ; dis quelles valeurs le contrat porte réellement (regarde `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\le_havre\balisage.json` et `port_2000`) et laquelle veut dire « nuit seulement » ; un feu sans `exhibition` est un feu de nuit.
3. Le changement le plus court : pas de nouveau composant, pas d'option ; le seuil de perception existant (`feux.gd:109`) reste tel quel.
4. Essai court : un script GDScript sous `--headless`, hors des fichiers suivis par git, qui vérifie : soleil à +10° et à −3° : feu de nuit éteint ; à −7° : allumé ; feu de jour ou permanent : allumé aux trois hauteurs. Donne la commande et le résultat.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\feux_jour_vue3d.md`, court : ce qui a changé (fichier:ligne), valeurs d'`exhibition` trouvées, commande et résultat du contrôle, défauts pris, ce qui reste à voir à l'écran par ETDEL. Termine par une liste de références.
