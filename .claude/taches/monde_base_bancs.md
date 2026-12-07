# Monde, base de la baie de Seine — mesure : les bancs notables ont-ils une sonde ?

Tâche de mesure confiée par la session principale du chantier `base` (règle du § 14.6 de `docs/90_organisation.md` : les mesures passent par un agent). Agent du domaine : `monde_s57`. **Rien n'est modifié dans le dépôt** : mesure, vue et rapport seulement.

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base`, commit `6a57054`, propre). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

La cellule de base `build/enc/ENC_ROOT/XX3SEINE.000` (1:180 000, fenêtre de la baie de Seine) est validée par ETDEL. Ses dérivés sont dans `build/derives/base/derives_u3.gpkg` (`DEPARE_A` avec `DRVAL1`, `DRVAL2` ; `DEPCNT_L` ; `SOUNDG_P` avec `sonde`), en Lambert Manche ; le MNT est `maitres/base/mnt_maitre.tif` (m au-dessus du niveau moyen ; profondeur = ZH du lieu − cote, ZH lu par `maree.evaluation.surface("ZH", x, y)`). Les sondes viennent de `outils/monde_s57/derives.py` : la maille la moins profonde de chaque carré de 3,6 km **entièrement en eau et hors estran** ; il y en a 103, aucune près des côtes.

Question d'ETDEL (15/11/2026) : ces sondes lui suffisent, « sauf si il y a des bancs de sable notable ». Il faut donc savoir si des bancs ou hauts-fonds notables de la fenêtre restent sans sonde sur la carte.

## À faire
1. **Relever les hauts-fonds fermés** des dérivés : toute zone de profondeur moins profonde que ce qui l'entoure et détachée de la côte (zone `DEPARE_A` dont le contour ne touche aucune terre du maître `maitres/base/maitre.gpkg`, et dont les voisines sont plus profondes), estran compris (bancs découvrants). Pour chacune : position (Lambert Manche et WGS84 en degrés et minutes), tranche (`DRVAL1`–`DRVAL2`), surface, moindre profondeur lue au MNT sous le ZH du lieu (négative : découvre, de combien), tranche de l'eau qui l'entoure, distance à la côte, nombre de sondes de la carte dans la zone et sonde la plus proche (distance, valeur).
2. **Nommer** ceux qu'une source ouverte nomme : OSM dans les PBF de la fiche (`[sources].osm` de `config/zones/base.toml` ; objets `seamark:type`, `natural=shoal`, `natural=reef`, `place`, noms de bancs), ou le balisage du SHOM (`telechargements/shom_balisage`, noms de bouées qui portent celui d'un banc), sans rien inventer : un banc sans nom dans ces sources reste « sans nom », avec sa position. Ne lis aucune carte marine du SHOM pour cela.
3. **Dire lesquels sont notables et sans sonde** : classe-les (découvrant ; moins de 5 m ; 5 à 10 m ; plus) et par surface ; propose un seuil de « notable » justifié (`# ESTIME` : par exemple 1 mm² de carte, ou toute zone découvrante ou de moins de 5 m détachée de la côte), et donne la liste des bancs notables sans aucune sonde dans leur zone.
4. **Une vue** `build/apercus/base/bancs.png` : la fenêtre, terre, tranches de profondeur, sondes de la carte, et chaque haut-fond fermé marqué (vert : porte une sonde ; rouge : n'en porte pas), avec son rang dans le tableau ; un agrandissement de l'estuaire de la Seine si la fenêtre entière ne suffit pas. Matplotlib en `Agg`, aucune fenêtre. Regarde la vue (lecture d'image) et dis ce qu'elle montre.
5. **Si des bancs notables sont sans sonde**, propose la règle la plus simple pour leur en donner une (par exemple une sonde au point le moins profond de chaque haut-fond fermé au-dessus du seuil, en plus de la grille), où elle irait dans `derives.py`, combien de lignes, et ce qu'elle changerait pour les patchs du Havre et de Port 2000 (rien, de préférence). **Ne la code pas.**
6. **Rapport** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_bancs.md` : méthode, tableau complet, liste des bancs notables sans sonde, proposition, doutes. Terminer par une liste de références.

## Règles
- Aucun fichier du dépôt n'est créé ni modifié (ni code, ni fiche, ni maître, ni dérivés, ni cellule) ; seuls s'écrivent la vue dans `build/apercus/base/`, le rapport, et ton script de mesure dans ton dossier temporaire (pas dans le dépôt).
- Aucun téléchargement, aucun commit, aucune fenêtre à l'écran. Ne relance ni `derives` ni `exporteur`.
- Rien n'est inventé : chaque nom a sa source ; chaque seuil est `# ESTIME` avec sa méthode.

## Terminé quand
Le rapport dit, chiffres à l'appui, si des bancs notables de la fenêtre sont sans sonde sur la carte, lesquels, et ce qu'il faudrait pour y remédier.

## Références
Documents utilisés : `docs/30_monde.md` § 7.8.2 ; `docs/90_organisation.md` § 14.6 ; `.claude/taches/journal/monde_base_baie_de_seine.md`.
Documents utiles : `outils/monde_s57/derives.py` (sélection des sondes), `maree/evaluation.py`, `config/zones/base.toml`.
