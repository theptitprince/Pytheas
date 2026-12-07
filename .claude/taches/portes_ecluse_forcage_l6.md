<!-- ETDEL © 2026 — tâche : portes d'écluse, trois contrôles de clôture (27/11/2026) -->
# Portes d'écluse : L6, trois contrôles de clôture

Copie : `chantiers\portes` (Pytheas, `chantier/portes`, tête d3dfc78) ; Phileas : `chantiers\portes_phileas` (345f48e). Interpréteur : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` sur la copie, `pytheas.__file__` vérifié dans la copie avant tout lancement.

1. **Rejeu sur le commit** (`validation`) : rejouer au bit près, sur d3dfc78 tel quel, la session journalisée de L5 (voir `journal\portes_ecluse_forcage_l5.md`). Relever les pas, forçages, levées, contacts, et le verdict de l'outil.
2. **Forçage en préparation** (`validation`) : serveur du chantier sur le monde de L5 avec un poste instructeur, forcer une porte pendant la préparation de l'exercice, puis Lancer. Vu au poste (porte rouge, « (forcée) ») et au journal (ligne `portes` au pas du lancement ou avant). Capture dans `captures\maree_portes\07_forcage_preparation.png`.
3. **Marée et portes dans un même message** (`environnement`) : un test qui envoie un seul message `environnement` avec un réglage de marée et `portes_forcees`, puis vérifie les deux, appliqués au même pas. Si le test échoue, corriger à la racine (le plus petit changement), commiter sur `chantier/portes`.

`pytest -m "not lent"` passe avant la remise. Commit : identité theptitprince par variables d'environnement, message en français, sans mention d'outil, sans push.
Rapport : `journal\portes_ecluse_forcage_l6.md`.
