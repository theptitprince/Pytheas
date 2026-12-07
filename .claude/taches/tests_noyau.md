Tâche : écrire les tests du noyau de Pytheas. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_tests.md` (principe, où, comment, ce que tu rends).

Ton dossier : `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\noyau\`. Consigne de référence : `docs/00_cadre.md` (§ 2 à § 4) et les règles absolues de `CLAUDE.md`.

À couvrir, une exigence par test :
- § 4.5, contrat des modules : aucun module de `pytheas/serveur/physique/` ne garde d'état dans `self` ni ne modifie l'état reçu (appeler `derivees`, `efforts`, `maj_discrete` deux fois rend la même chose et laisse l'état et le module intacts) ; ordre du registre conforme au § 4.5.
- Règle 6 : les degrés de liberté gelés restent exactement nuls après des centaines de pas sous vent et courant.
- § 4.7, conventions et signes, sur le KVLCC2 et l'E-Flexer : barre à tribord → abattée sur tribord (r > 0) ; gîte, cabrage, cinématique horizontale du § 4.7.
- § 4.8, déterminisme : pas fixe de 20 ms ; même empreinte d'état sur deux lancements du même exercice avec les mêmes ordres ; sauvegarde puis restauration en cours de route, suite identique au bit près ; indépendance de `PYTHONHASHSEED` (sous-processus) ; ordres appliqués au début d'un pas et journalisés avec son numéro.
- Règle 3, serveur sans écran : après l'import de `pytheas.serveur`, aucune bibliothèque graphique n'est chargée (`sys.modules`, dans un sous-processus).
- Règle 8 : variables BLAS à 1 avant l'import de numpy ; points d'entrée protégés par `if __name__ == "__main__":`.
- § 4.4, protocole : toutes les trames de `pytheas/commun/exemples_protocole/` sont valides pour `pytheas/commun/protocole.py` et se relisent à leur forme canonique ; les trames invalides fournies sont refusées ; les constantes de `protocole.py` et de `D:\CLAUDE_CODE\_SIMU\Phileas\reseau\protocole.gd` sont identiques (lecture du texte GDScript) ; version du protocole refusée si elle diffère.
- Dépôt (ce que rien ne doit jamais publier) : en-tête « ETDEL © 2026 — … » des fichiers suivis par git écrits à la main (py, gd, toml, md ; `.bat` en ASCII pur, CRLF, « ETDEL (c) 2026 - ») dans Pytheas et dans `D:\CLAUDE_CODE\_SIMU\Phileas` ; aucun fichier suivi ne nomme l'outil de développement ni le prénom de l'utilisateur (mots interdits : claude, anthropic, co-authored, et le prénom, à lire dans `git config`/chemin d'utilisateur sans l'écrire en clair dans le test : compare en minuscules à `Path.home().name`) ; numéro de version concordant (`pytheas/__init__.py`, `Phileas/project.godot`, `README.md`, `README.en.md`, `CHANGELOG.md`).

Hors de ta tâche : `pytheas/commun/geo.py` (une autre session y travaille : aucun test de géodésie). D'autres agents corrigent en ce moment `reseau.py`, `monde.py`, `salle.py`, `flux.py`, `publication.py`, `protocole.py` et les trames d'exemple : un échec peut venir d'un fichier à moitié modifié ; relance une fois à la fin, et rapporte ce qui échoue encore sans toucher au code.
