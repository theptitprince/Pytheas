<!-- ETDEL © 2026 — journal monde_derives_gpkg_date (agent monde_s57) -->
# Dérivés .gpkg à date fixe
- Changement : `outils/monde_s57/derives.py` (imports l.34 et 40 ; l.427 fixe `OGR_CURRENT_DATE` = `DATE_FICHIER` de `maitre_essai.py:60`, comme `base_terre.py:472` ; l.435 le remet à zéro après les écritures).
- Preuve (écriture dans un dossier temporaire par `derives.BUILD`, `build\` intact) : base_val_de_saire (u3) et le_havre (port, u4), deux passes, mêmes octets ; couches DEPARE_A, DEPCNT_L, SOUNDG_P, BUAARE_A identiques à `build\derives\<zone>\` (lecture des couches). Cellules S-57 : non produites (exporteur écrit dans `build\`).
- Autres écrivains sans date fixe (pyogrio, `last_change` = heure courante) : `gabarit.py:133` (`creer`, maîtres ; fixe seulement quand l'appelant pose l'option : `base_terre`, `maitre_essai`), `fonds.py:555`, `navigation.py:512`, `releve_carte.py:268`, `squelette.py:599` (emprise.gpkg). Non modifiés (hors périmètre de la tâche, maîtres versionnés).
- Commit : voir `git log` de `chantier/fusion_seine`, « derives : date du GeoPackage fixée ».

Références : docs/30_monde.md § 7.8.2 ; outils/monde_socle/base_terre.py.
- Suite : date fixe étendue à gabarit.py (contexte `date_fixe()`, `DATE_FICHIER`), fonds.ajouter, navigation.ecrire, releve_carte.ecrire, squelette (emprise.gpkg) et derives ; preuve : `gabarit.creer` deux fois, mêmes octets, option restaurée même sur exception (rien lancé sur maitres\ ni build\) ; commit voir git log.
