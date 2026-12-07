# Rapport — clôture 0.25.0 (11/11/2026)

**Fichiers touchés** : `Pytheas/pytheas/__init__.py` et `Phileas/project.godot` (0.25.0) ; `Pytheas/README.md` et `README.en.md` (badge de version, badge de statut passé à « 0.26.0 en cours », encadré NOTE, « Version actuelle », ligne « Réorganisation (0.25.0) livré » dans le tableau, 0.25.0 retirée de « Suite ») ; `Pytheas/CHANGELOG.md` (section « En cours — 0.26.0 Navires (clôture) » d'après les À faire 0.26.0 des documents 10, 20, 40 et 50, puis « 0.25.0 — 11/11/2026 — … » : réorganisation, prise de commande, conformité du code aux consignes, navires déjà faits pour 0.26.0, avertissement sur le rejeu ; `phileas/project.godot` corrigé en `Phileas/`). Fins de ligne remises selon `.gitattributes` : 12 fichiers de Pytheas, 46 de Phileas (CRLF → LF ; les deux `.ps1` LF → CRLF).

**Contrôles** (sur `git status`) : numéro 0.25.0 partout ; les « 0.24.0 » qui restent sont des commentaires qui datent un changement, pas la version actuelle. En-têtes : tous présents ; seul `Phileas/project.godot` n'en a pas (fichier généré par Godot, exempté comme les `.tscn`). Fichiers interdits : aucun (pas de `tests/`, `.claude/`, `docs/`, captures, paquets, modèles importés, `dist/`, `build/` ; ils sont ignorés). Mots interdits : aucun. `.bat` en ASCII et CRLF. Fins de ligne : conformes après correction.

**Tests** : `pytest tests -q -m "not lent"` : 2 228 réussis, 16 échecs attendus, 23 désélectionnés, 0 échec (2 min 22 s).

**Pytheas, à commiter** : les 112 fichiers modifiés (dont `CHANGELOG.md`, README, `pyproject.toml`, `navires/*/navire.toml`, `pytheas/**`, `installation/**`) et la suppression de `pytheas/passerelle_gnomon/__init__.py`. Aucun fichier nouveau. Rien à écarter : `tests/`, `dist/`, `build/`, `enregistrements/`, `modeles_tiers/`, `monde/essai/paquet/`, et les `manifeste.json`, `modele_importe.glb`, `vue_*.png`, `vues.json` des navires restent ignorés.

**Phileas, à commiter** : les 47 fichiers modifiés (`.gd`, `.gdshaderinc`, `project.godot`) et 3 nouveaux : `.gitattributes`, `socle/horloge.gd`, `socle/horloge.gd.uid`. Les 6 `addons/godot_ocean_waves/shaders/*.glsl.import` sont marqués modifiés, mais leur contenu est identique à HEAD (même empreinte, après `godot --import`) : `git add` les fait disparaître, il n'y a rien à commiter pour eux.

**Messages proposés**
- Pytheas : `Pytheas 0.25.0 — réorganisation, conformité du code aux consignes (heure du serveur, NMEA en temps simulé, générateurs aléatoires, --sans-module, feux selon l'annexe I, fin de route continuer), banc au § 5.13`
- Phileas : `Phileas 0.25.0 — heure de simulation du serveur partout, déplacement hors pause, feux des modèles reçus, fin de route continuer, options d'essai retirées`

**Pour l'agent principal** : la contradiction du § 5.13 avec le banc sur E4-10 (28,5 s, navire libre, écart à 89,3 % retiré dans le document mais toujours consigné par le banc ; `verification_essai.md`) reste à trancher. La « Suite » des README et l'état du § 15 (« 0.25.0 en cours ») de `docs/90_organisation.md` sont à mettre à jour par toi, ainsi que le « Jalon en cours » de `CLAUDE.md`. Je n'ai rien commité.

## Références
- Documents utilisés : `CLAUDE.md` ; `docs/90_organisation.md` § 14 et § 15 ; À faire 0.26.0 de `docs/10_physique.md`, `20_instruments.md`, `40_navires.md`, `50_postes.md` ; rapports de `.claude/taches/journal/` du 10/11 (hors `monde_*`) et `verification_essai.md` ; `.claude/taches/brief_corrections.md` ; `git diff` de Pytheas et de Phileas.
- Documents utiles : `Pytheas/.gitattributes`, `Phileas/.gitattributes` ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md`.
