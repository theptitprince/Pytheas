Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`, et les documents qu'elle cite. Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde), et tu n'écris que dans `outils/monde_recette/` et `build/recette/` : d'autres agents travaillent sur d'autres fichiers.

## But
La **recette croisée** de la procédure (`docs/30_monde.md`, § 7.10.1, et § 7.8.1 étape 9), écrite et rodée sur le monde d'essai : un contrôle **indépendant** de ceux que chaque outil lance sur sa propre sortie. Tu écris d'après la procédure et les formats des fichiers, jamais en reprenant le code des outils contrôlés (leurs en-têtes pour le format, oui ; leurs contrôles, non).

## Ce qui existe (lecture seule)
- Maître d'essai : `maitres/essai/maitre.gpkg`, `mnt_maitre.tif`, fiche `config/zones/essai.toml` (emprise, `[niveaux]` `zh` et `pm95` en mètres par rapport au niveau moyen) ; schéma dans `outils/monde_s57/gabarit.py` (`id_monde`, `id_support`, `ecart`, `ecart_motif`, `x3d_hauteur` = cote du dessus au-dessus du niveau moyen). Production : `python -m outils.monde_s57.maitre_essai`.
- Monde produit, `build/godot/` : `monde.json`, `tuiles/index.json`, par tuile `tuiles/1000/<i>_<j>/` (`altitude.bin` et `.json`, `terrain.glb`, `ouvrages.glb`, `mobilier.json`), `balisage.json`, `obstacles.json`, `bathy/essai.bin` et `.json`. Formats en tête de `outils/monde_3d/generer.py` et `outils/monde_3d/donnees_moteur.py` ; production : `python -m outils.monde_3d.generer --zone essai`, puis `python -m outils.monde_3d.donnees_moteur --zone essai`. Repère d'un `.glb` : X = Est, Y = haut, −Z = Nord depuis le coin sud-ouest de la tuile ; nœud nommé par son `id_monde`.
- Cellule S-57 et dérivés cartographiques (`build/enc/ENC_ROOT/`, `build/derives/essai/`) : en cours d'écriture ; contrôle-les **s'ils sont là**, sinon dis-le sans échouer.
- Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` (3.15 ; numpy, pyproj, shapely, pyogrio avec GDAL 3.12 et son pilote S-57, rasterio ; `from pytheas.commun import geo`). Un `.glb` se relit avec la bibliothèque standard. Outils lancés depuis la racine ; `outils/chemins.py`.

## À livrer
1. `python -m outils.monde_recette.recette --zone essai`, code de sortie 0 ou 1, qui déroule les contrôles du § 7.10.1 applicables aujourd'hui :
   - concordance par identifiant maître ↔ `balisage.json` ↔ `obstacles.json` ↔ `ouvrages.glb` ↔ `mobilier.json` (↔ cellule si elle existe) : écart de position inférieur à 5 cm, aucun objet manquant ni en trop ;
   - fonds : grilles d'altitude et grille physique égales au MNT maître ; si les dérivés ou la cellule existent, profondeur de la carte ≤ profondeur du fond en tout point testé ;
   - obstacles : chaque épave, roche ou obstruction du maître dans `obstacles.json` ;
   - bouées en eau, jamais sur la terre ni dans un ouvrage ; marques fixes à moins de 20 m de leur support ;
   - cotes : dessus de chaque ouvrage du `.glb` à son `x3d_hauteur` ; cote d'une marque posée sur un ouvrage égale à la cote réelle du dessus de cet ouvrage, à 5 cm ;
   - géométries valides du maître, identifiants uniques.
2. Le journal des écarts (§ 7.11.4) : filtre sur `ecart` et `ecart_motif`, dans `build/recette/<zone>/journal_ecarts.csv`.
3. Un rapport `build/recette/<zone>/rapport.md` : chaque contrôle, son résultat chiffré, ce qui n'a pas pu être contrôlé et pourquoi ; il se termine par une liste de références (documents utilisés, puis documents utiles).
4. La preuve que la recette sait échouer : défauts injectés dans une copie temporaire (objet déplacé de 10 cm, bouée à terre, obstacle retiré), tous détectés.

## Hors champ
Comparaisons OpenSeaMap ↔ SHOM et feux ↔ liste des feux, contrôles visuels, bon côté du chenal pour les latérales (dis seulement comment tu le ferais). Le moins de code possible.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement ; chaque tolérance avec son § de la procédure ou `# ESTIME` et sa méthode. Retire le `.gitkeep` de `outils/monde_recette/`. **Aucun commit.** Ne touche à aucun fichier d'un autre agent ni à `docs/` : un défaut trouvé dans une sortie se signale, il ne se corrige pas.

## Compte rendu, 40 lignes au plus
La commande et sa sortie réelle ; les défauts trouvés dans le monde d'essai (objet, écart) ; ce qui n'est pas contrôlé ; ce que tu n'as pas vérifié.
