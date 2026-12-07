Tâche : écrire les tests de l'environnement de Pytheas. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_tests.md` (principe, où, comment, ce que tu rends).

Ton dossier : `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\environnement\`. Ton périmètre de lecture : `pytheas/serveur/environnement/` et `pytheas/serveur/physique/vent.py`. Consigne de référence : `docs/10_physique.md` § 5.7 (vent) et § 5.8 (courant et marée), `docs/50_postes.md` § 10.2 (ce que l'instructeur règle : vent, courant, visibilité, zones d'environnement, rampes), `docs/00_cadre.md` § 4.8 (un générateur aléatoire par sous-système et par navire).

À couvrir, une exigence par test :
- § 5.7 : efforts du vent (signes selon le bord, nul sans vent, ordres de grandeur sur l'E-Flexer et le KVLCC2 d'après les valeurs que cite le §), vent apparent contre vent vrai, rafales.
- § 4.8 : rafales reproductibles (même graine, mêmes rafales) ; ajouter un navire ou un capteur ne change pas les rafales des autres ; l'état des tirages fait partie de l'état sauvegardé (si le § le dit et que le code ne le fait pas : test xfail strict, avec le §).
- § 5.8 tel qu'il est en vigueur aujourd'hui : courant uniforme et courant par zones, effet sur la vitesse fond (corps rigide sur la vitesse fond, hydrodynamique sur la vitesse relative à l'eau : un navire stoppé dérive à la vitesse du courant) ; hauteur d'eau = sonde + marée ; masse volumique.
- § 10.2 : zones d'environnement dessinées par l'instructeur (dedans, dehors, transition), rampes de vent et de visibilité, réglages journalisés.

Ne teste pas ce que les « À faire » rangent au socle (marée des scénarios VE et ME, Lambert Manche, courant en trois points) : ce n'est pas encore exigé. Hors de ta tâche : `pytheas/commun/geo.py`. D'autres agents corrigent en ce moment `monde.py`, `reseau.py`, `salle.py` : passe par les modules de l'environnement en mémoire plutôt que par le serveur.
