# Monde, base — préparation de l'extension : côte française de Cherbourg à Dunkerque

Tâche de préparation confiée par la session principale du chantier `base` (règle du § 14.6 de `docs/90_organisation.md` : préparations, inventaires et mesures par un agent). Agent du domaine : `monde_socle`. **Inventaire, mesures et proposition seulement : rien n'est téléchargé, rien n'est produit, rien n'est modifié dans le dépôt.**

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base`, commit `0e9caf7`, propre). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`. Sources : `D:\CLAUDE_CODE\_SIMU\Monde\sources` (`outils/chemins.py` : `SOURCES`), registre `sources/registre.csv`, table des jeux dans `outils/monde_socle/telecharger.py`.

La base de la fenêtre de la baie de Seine est faite et validée par ETDEL (journal `.claude\taches\journal\monde_base_baie_de_seine.md`, à lire en entier, avec les rapports `monde_base_terre_mer.md`, `monde_base_mnt.md`, `monde_base_cellule.md`, `monde_base_estran.md`) : une fiche `config/zones/base.toml`, un maître terre/mer depuis le trait de côte OSM, un MNT à 25 m (RGE ALTI à 5 m du WMS de l'IGN + MNT de façade du SHOM au niveau moyen), une cellule U3 au 1:180 000 (`XX3SEINE.000`), par `outils/monde_socle/base_terre.py`, `base_fonds.py`, puis `outils/monde_s57/derives.py`, `exporteur.py`, `apercu.py`. Mesuré sur cette fenêtre (66 × 57 km, 6,2 millions de mailles) : RGE ALTI 49 dalles de 10 km, 748 Mo ; MNT 21,8 Mo ; dérivés 12 à 19 minutes et 1,8 Gio de mémoire ; cellule 939 Ko.

Décisions d'ETDEL du 15/11/2026 : la base s'étend à la **côte française de Cherbourg à Dunkerque, les deux inclus** (pas la rive anglaise pour l'instant) ; elle aura aussi sa 3D, « pour le paysage côtier grossier » (tuiles de terre tirées du MNT de base, niveaux grossiers de 2, 4 et 8 km, § 7.5.2 et § 7.5.3), produite quand le raccord base + patchs existera ; pas de généralisation de la bande 3 (elle élargissait l'estran).

À lire : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` § 7.3.1, § 7.3.5, § 7.3.6, § 7.4, § 7.5, § 7.11, § 7.13.

## À faire
1. **Découpage proposé.** La fenêtre unique ne s'agrandit pas telle quelle (114 millions de mailles de Cherbourg à Dunkerque : les dérivés n'y tiennent pas en mémoire, et une ENC ne dépasse pas 5 Mo). Proposer un pavage en fenêtres de méridiens et de parallèles, calé sur la fenêtre existante (0°24' O à 0°30' E, 49°15' à 49°45' N, qui ne bouge pas), qui couvre la côte française de Cherbourg (rade et port compris) à Dunkerque (jusqu'à la frontière belge), avec la bande terrestre de 15 km (§ 7.3.6) et la mer au large. Pour chaque fenêtre : bornes, taille en km et en mailles de 25 m, part de terre, de mer, ce qu'elle contient (ports, caps). Dire clairement, carte à l'appui :
   - jusqu'où au large la base peut aller sans la rive anglaise : une cellule dont la zone à données touche une terre que le maître n'a pas la montrerait en mer ; mesurer, fenêtre par fenêtre, si la côte anglaise ou les îles Anglo-Normandes y entrent (trait de côte des extraits OSM présents, `osm_overpass_etendue`, ou la région de `config/region_manche.toml`), et proposer la limite Nord la plus simple (fenêtres qui s'arrêtent avant, ou limite en mer) ;
   - les fenêtres déjà couvertes par des patchs en cours (Le Havre, Port 2000, Antifer, Seine) ;
   - deux ou trois variantes de taille de fenêtre si le choix n'est pas évident (même taille que l'existante, plus grande au large…), avec ce que chacune coûte.
2. **Sources par fenêtre : ce qui est là, ce qui manque.**
   - Trait de côte OSM : quels extraits Geofabrik couvrent quelles fenêtres (présents : basse et haute Normandie, Nord-Pas-de-Calais, Kent ; manquants : à nommer, avec adresse et taille lues sur le site de Geofabrik si tu peux les lire sans télécharger le fichier, sinon dis-le) ; vérifier sur les extraits présents que le trait de côte est continu, sans bout libre, sur les fenêtres qu'ils couvrent (méthode du journal).
   - Relief : nombre de dalles de 10 km du RGE ALTI à 5 m par fenêtre et au total (grille fixe de `telecharger.dalles`), en ne comptant que les dalles qui touchent la terre ou la bande de 15 km si c'est simple, volume en Mo (16 Mo par dalle), durée estimée (mesurée : 49 dalles en quelques minutes, une coupure 504).
   - Fonds : le MNT de façade au niveau moyen couvre-t-il toutes les fenêtres (emprise, trous) ?
   - Niveaux : surfaces `maree/ZH.f32` et `PM95.f32` (couverture, vides), sites des RAM rattachés à l'IGN69 le long de la côte (nombre, plus grand intervalle sans site).
3. **Ce que les outils doivent changer**, sans le coder : `base_terre.py` et `base_fonds.py` portent `ZONE = "base"` et la fenêtre de `region_manche.toml` ; dire le changement le plus petit pour qu'ils produisent plusieurs fenêtres (une fiche par fenêtre ? un argument ?), comment se nomment zones, maîtres, identifiants et cellules (`XX3` + 5 caractères ; noms choisis par l'agent, à dire en une ligne, sans question à ETDEL), et ce qui se passe au bord commun de deux fenêtres (terres coupées, isobathes qui ne se raccordent pas, sondes) : mesure ou raisonnement, et le contrôle qu'il faudrait.
4. **Coûts.** Par fenêtre et au total : téléchargement, calcul (terre/mer, MNT, dérivés, export), taille des maîtres (le MNT de la baie de Seine fait 21,8 Mo et est versionné : dire ce que pèserait le tout dans le dépôt et proposer de le versionner ou non), taille des cellules. Pour la 3D à venir : nombre de tuiles de 1 km qui portent de la terre, par fenêtre et au total (compté sur le trait de côte OSM ou estimé, méthode dite).
5. **Ordre proposé** pour produire les fenêtres (par exemple de proche en proche depuis la baie de Seine), et la liste exacte des téléchargements à demander à ETDEL (jeu, source, adresse, taille, licence), en un tableau.
6. **Une vue** `build/apercus/base/extension.png` : la côte de Cherbourg à Dunkerque, le pavage proposé (fenêtre existante distinguée), le trait de côte disponible, les dalles du RGE ALTI à télécharger, les patchs en cours, la rive anglaise. Matplotlib `Agg`, aucune fenêtre. Regarde-la (lecture d'image).
7. **Rapport** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_extension_preparation.md`, terminé par une liste de références.

## Règles
- Aucun téléchargement de données (lire une page de catalogue pour une taille ou une adresse est permis ; ne télécharge aucun fichier de données). Aucun fichier du dépôt créé ni modifié ; seuls s'écrivent la vue dans `build/apercus/base/`, le rapport, et tes scripts hors du dépôt (dossier temporaire du système). Ne lance ni `telecharger` avec un nom de jeu, ni `registre`, ni les outils de production.
- Aucun commit, aucune fenêtre à l'écran. Rien n'est inventé : chaque chiffre vient d'une mesure dite ou est marqué estimé avec sa méthode.
- Le moins possible : c'est une préparation, pas une étude ; une proposition nette, ses chiffres, ses variantes s'il y a un vrai choix.

## Terminé quand
Le rapport donne un pavage proposé avec sa carte, la liste des téléchargements à demander, les changements d'outils nécessaires et les coûts ; `git status --short` est resté vide.

## Références
Documents utilisés : `docs/30_monde.md` § 7.3, § 7.4, § 7.5, § 7.11, § 7.13 ; `docs/90_organisation.md` § 14.6 ; journal `monde_base_baie_de_seine.md`.
Documents utiles : `outils/monde_socle/telecharger.py`, `base_terre.py`, `base_fonds.py` ; `config/region_manche.toml` ; `config/zones/base.toml`.
