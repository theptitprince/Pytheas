<!-- ETDEL © 2026 — tâche : banc d'essais complet de tous les navires sur main (27/11/2026) -->
# Banc complet sur `main` (agent `validation`)

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\portes_banc` (branche `chantier/portes_banc`, partie de `main` 176a7cc, aucun changement de code). Interpréteur : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, lancé par `-m` depuis la racine de la copie, `PYTHONPATH` fixé à la copie ; vérifier que `pytheas.__file__` est dans la copie avant de lancer.

1. Lancer, en arrière-plan : `python -m pytheas.banc_essais --complet --rapport --tracer --sortie enregistrements\rapports\banc` (sortie dans la copie ; si elle est un lien vers `Pytheas\enregistrements`, écrire plutôt dans `enregistrements\rapports\banc_main_20261127`).
2. Ne modifier aucun fichier de code ni de fiche. Aucun coefficient publié ne se retouche.
3. Rendre la table des écarts : par navire, essais, mesures, conformes, écarts consignés, non-conformités ; chaque non-conformité et chaque écart nouveau par rapport au dernier banc complet (`Pytheas\enregistrements\rapports\banc_deux_temps\rapport_complet.md` du 17/11/2026, et le banc du quatre-temps MaK du 23/11/2026 s'il est trouvé) avec sa valeur, sa borne et sa source.
4. Quatre-temps (questions ouvertes 9 et 10 de `docs\10_physique.md`) : relever ce que le banc mesure du premier palier (temps à 50 % de puissance après l'ordre, depuis le Stop, mode combiné) pour chaque navire à quatre-temps ; comparer au tableau MaK (≈ 49 s). Dire si un essai le juge ; ne rien corriger.
5. Durée, code de sortie, chemin du rapport.

Rapport : `.claude\taches\journal\banc_complet_main.md`, terminé par ses références.
