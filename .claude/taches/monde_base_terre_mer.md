# Monde, base de la baie de Seine — étape 2 : fiche et maître terre/mer

Tâche confiée par la session principale du chantier `base` (plan validé par ETDEL le 15/11/2026). Agent du domaine : `monde_socle` (`D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`, à lire).

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base` du dépôt Monde). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`. Sources non versionnées : `D:\CLAUDE_CODE\_SIMU\Monde\sources` (`outils/chemins.py` : `SOURCES`).

À lire : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` § 7.2, § 7.3, § 7.5.1, § 7.6.1 à § 7.6.3 ; la tâche mère `.claude\taches\monde_base_baie_de_seine.md` (règles) et son journal `.claude\taches\journal\monde_base_baie_de_seine.md` (état des lieux, mesures) ; `outils/monde_s57/gabarit.py`, `outils/monde_s57/squelette.py` (`terre_mer`, `nouer`, `morceaux`), `outils/monde_s57/maitre_essai.py` (`controler_maitre`, `ok`), `outils/monde_3d/sol.py` (`lire_osm` : lecture d'un PBF par le pilote OSM de GDAL), `config/zones/le_havre.toml` (forme d'une fiche).

La base (§ 7.5.1) : toute la fenêtre de la baie de Seine (0°24' O à 0°30' E, 49°15' N à 49°45' N, `[fenetre_demarrage]` de `config/region_manche.toml`), générée automatiquement. **Elle ignore les ports** : trait de côte OSM tel quel, en côte naturelle, aucun ouvrage (ni quai, ni digue, ni plan d'eau de port rouvert). Version « basique ».

Déjà mesuré par la session principale : le trait de côte `natural=coastline` des deux PBF Geofabrik (`telechargements/osm_geofabrik/basse-normandie-261102.osm.pbf` et `haute-normandie-261102.osm.pbf`, couche `lines`, étiquette dans `other_tags`) fait, fusionné, une seule ligne continue de 0,4841° E 49,8083° N à 0,4668° O 49,3378° N : il traverse toute la fenêtre sans bout libre. Fenêtre en Lambert Manche : x 567 252 à 633 450, y 444 819 à 501 613.

## À faire
1. **Fiche** `config/zones/base.toml` (fichier nouveau ; ne toucher à aucun autre fichier de `config/zones/`) :
   - `[zone]` : code `BASE` (§ 7.3.7), nom « Base, baie de Seine ».
   - `[emprise]` : rectangle calé sur la grille de tuiles de 1 km qui contient la fenêtre ; `contour` = la fenêtre elle-même, ses quatre côtés de méridiens et de parallèles, les parallèles densifiés pour que la flèche en Lambert Manche reste sous le centimètre (un parallèle y est un arc) ; calculé par l'outil depuis `region_manche.toml` et écrit dans la fiche, ou calculé à la volée si les outils de patch n'ont pas besoin de le lire dans la fiche : choisir le plus simple et le dire.
   - `[echelles]` : `u3 = 180000`. `[s57]` : `cellule = "SEINE"` (soit `XX3SEINE.000`), édition 1. `[mnt]` : `pas_m = 25`.
   - `[sources]` : les deux PBF ; pas de `[niveaux]` à valeur unique : le ZH et la PM du coefficient 95 varient de 1 m dans la fenêtre (journal), la base lira les surfaces `maree/ZH.f32` et `maree/PM95.f32`. Ne mettre dans la fiche que ce que cette étape emploie ; les étapes suivantes l'enrichiront.
2. **Outil** `outils/monde_socle/base_terre.py` (`python -m outils.monde_socle.base_terre`) : écrit `maitres/base/maitre.gpkg` au gabarit (`gabarit.creer`), avec :
   - `LNDARE_A` : les terres de la fenêtre = fenêtre − mer, la mer étant ce qui est à droite du trait de côte OSM (convention OSM : terre à gauche). Réemployer `squelette.terre_mer` si elle s'y prête telle quelle (elle rouvre les plans d'eau `natural=water` qui communiquent avec la mer et traite les digues : la base n'en veut pas — lui passer des voies sans digues et aucune eau, ou n'en reprendre que le principe ; ne pas modifier `outils/monde_s57/`).
   - `COALNE_L` : le contour des terres hors des côtés de la fenêtre, sommets partagés avec `LNDARE_A` (§ 7.6.3).
   - `id_monde` `BASE-LNDARE-0001`…, `BASE-COALNE-0001`…, dans un ordre déterministe ; table `ids` (FIDN séquentiels, comme les autres maîtres : voir comment `squelette.py` ou `maitre_essai.py` la remplissent) ; `SORIND` et `SORDAT` comme au Havre (voir `squelette.py`), avec la date des données OSM (02/11/2026).
   - Trait de côte OSM gardé tel quel : pas de simplification, coordonnées à la grille du maître (0,01 m). Une île (anneau fermé) est une terre. Une terre minuscule : garder la règle la plus simple et la dire.
   - **Mêmes octets à la relance** : deux exécutions donnent le même `maitre.gpkg` (un GeoPackage porte des dates : voir l'option de configuration GDAL `OGR_CURRENT_DATE`, ou ce que font déjà les autres outils du dépôt ; le contrôler par empreinte SHA-256 dans l'outil ou le montrer dans le rapport).
   - Contrôles en fin de commande (arrêt à la première anomalie, comme les autres outils) : géométries valides ; terres et mer couvrent la fenêtre sans trou ni chevauchement ; chaque `COALNE_L` est sur le bord d'une terre et tout le bord des terres hors des côtés de la fenêtre est couvert ; identifiants uniques ; `controler_maitre` si elle s'applique à ce maître.
   - Aperçu `build/apercus/base/terre_mer.png` : toute la fenêtre, terre et mer, trait de côte, graticule en degrés et minutes, noms de quelques lieux lus dans OSM seulement s'ils sont à portée de main (sinon rien) ; et deux ou trois agrandissements utiles à la relecture (estuaire de la Seine jusqu'au bord Est, Le Havre et Antifer, Ouistreham et l'Orne). Matplotlib en `Agg`, aucune fenêtre.
3. **Rapport** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_terre_mer.md` : ce qui a été fait, fichiers créés, résultats des contrôles (sortie de la commande), nombres (terres, sommets, longueur de côte), **jusqu'où le trait de côte OSM remonte la Seine** (position du point le plus en amont, et ce que devient le fleuve au-delà : terre dans la base), ce que font les ports dans la base (Le Havre, Port 2000, Antifer, Ouistreham, Honfleur, Deauville : fermés par le trait de côte ou ouverts ?), tout choix fait et tout doute, ce qui devrait entrer dans la consigne. Terminer par une liste de références.

## Règles
- Périmètre : `config/zones/base.toml` (nouveau), `outils/monde_socle/base_terre.py` (nouveau), `maitres/base/`, `build/` de la copie de travail, le rapport. Rien d'autre : ni `outils/monde_s57/`, ni `outils/monde_3d/`, ni `outils/monde_recette/`, ni les autres fiches et maîtres, ni `D:\CLAUDE_CODE\_SIMU\docs\`, ni `chantiers\3D`, ni `chantiers\geo_monde`. Les outils existants peuvent être importés et appelés ; s'il leur faudrait un changement, l'écrire dans le rapport, ne pas le faire.
- Aucun téléchargement, aucun commit, aucune fenêtre ouverte à l'écran.
- Le moins de code possible : réemployer ce qui existe, pas d'option ni d'abstraction qu'on ne demande pas. En-tête « ETDEL © 2026 — <rôle du fichier> », identifiants en français sans accents, commentaires en français, aucune mention de l'outil de développement. Chaque constante : sa source en commentaire ou `# ESTIME` avec sa méthode.
- On ne retouche jamais une sortie : on corrige l'outil ou la fiche et on relance.
- Lancer l'outil deux fois et comparer les empreintes avant de rendre la main.

## Terminé quand
`python -m outils.monde_socle.base_terre` produit le maître et les aperçus, passe ses contrôles, donne les mêmes octets à la relance, et le rapport est écrit.

## Références
Documents utilisés : `docs/30_monde.md` § 7.3.7, § 7.5.1, § 7.6.1 à § 7.6.3 ; `.claude/taches/monde_base_baie_de_seine.md` et son journal.
Documents utiles : `outils/monde_s57/squelette.py`, `outils/monde_s57/gabarit.py`, `outils/monde_3d/sol.py`.
