<!-- ETDEL © 2026 — index de modeles_tiers (jamais versionné ni publié) -->
# Modèles reçus

Rien ici n'est versionné ni publié. Consigne : `docs/40_navires.md` § 8.5 (navires) et § 8.6 (consoles).

| Dossier | Contenu |
| --- | --- |
| `navires_recus/<source>/` | 12 navires, un dossier par modèle reçu : fichier tel que téléchargé et `source.toml` (`titre`, `auteur`, `lien`, `licence`, `date`, `fichier`, `notes`). La recette d'import est la section `[modele_3d]` de la fiche du navire (`source` : nom du dossier) ; `python -m pytheas.outils.importer_modele --fiches [noms]` écrit `modele_importe.glb` et `manifeste.json` dans `navires/<id>/` |
| `passerelles/<nom>/` | Consoles de la timonerie, écrans fixes et illustratifs : fichier reçu et `source.toml` de `ships_driving_systems_2` et de `integrated_navigation_system`. `python -m pytheas.outils.importer_modele --consoles` écrit `console.glb` dans chaque dossier (recettes : `CONSOLES` de `importer_modele.py`), dont `integrated_navigation_system_court`, tiré de `integrated_navigation_system` |

Crédit à afficher dans « À propos » pour les modèles CC-BY : voir leur `source.toml` et le `license.txt` de leur archive.
Les liens viennent des recherches faites avant la réception : à confirmer si un fichier diffère du modèle de la page.

## Références

### Documents utilisés
- `docs/40_navires.md` § 8.5 (modèles 3D des navires) et § 8.6 (passerelles).
- `pytheas/outils/importer_modele.py` ; exemple de `source.toml` : `bibliotheque/modeles_tiers_exemple/source.toml`.

### Documents utiles
- 3D Warehouse (Trimble), licence générale des modèles ; Sketchfab, licences Creative Commons des modèles.
