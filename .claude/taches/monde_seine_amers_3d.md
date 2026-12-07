Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.4.1, 7.6.5 (amers, règle des 90 %), 7.8.1 étape 7 et 7.9.1 à 7.9.4. Lis la préparation de la Seine, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine.md`. **Tâche de lecture et de mesure seulement** : tu n'écris qu'un fichier, `D:\CLAUDE_CODE\_SIMU\.claude\taches\amers_3d\seine.md`, et tes scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\7d150e70e4277fd7\497aff6a-d054-464f-be93-c0d9f2626dc9\scratchpad\seine_amers\`. Rien dans les dépôts, rien dans `sources/`, aucun téléchargement, aucune fenêtre, aucune opération git ; ne touche pas aux fichiers de `D:\CLAUDE_CODE\_SIMU\chantiers\seine` (un autre agent y travaille), tu peux les lire et lancer Python depuis ce dossier.

## Demande d'ETDEL (15/11/2026)
Dresser la liste des **amers et bâtiments remarquables** dont les tronçons de la Seine auront besoin en 3D, pour qu'une autre session les prépare d'avance. Tu ne modélises rien.

## Emprise
La Seine de la tête des digues de l'estuaire (x = 603 300 Lambert Manche) jusqu'à 48,9 km en amont de Honfleur le long de l'axe (amont du pont de Brotonne). Axe du fleuve : `C:\Users\Etienne\AppData\Local\Temp\claude\7d150e70e4277fd7\497aff6a-d054-464f-be93-c0d9f2626dc9\scratchpad\seine\axe.npy` (Lambert Manche, origine à Honfleur, vers l'amont) ; les scripts de la préparation sont à côté. Tronçons, par abscisse : T1 estuaire, de x = 603 300 à 5 km ; T2 Tancarville, 5 à 19,2 km ; T3 Port-Jérôme, 19,2 à 33 km ; T4 Caudebec, 33 à 48,9 km. Prends ce qui se voit du fleuve : jusqu'à 3 km de l'axe, davantage pour ce qu'une source dit remarquable de loin.

## Sources, toutes sur le disque (`D:\CLAUDE_CODE\_SIMU\Monde\sources`)
- SHOM Balisage maritime (`telechargements/shom_balisage`, couches des amers, réservoirs, pylônes, tours de feu) : position et attributs.
- NGA Pub 191 et Pub 114 (`telechargements/msi_nga`) : ce qu'elles disent remarquable (« conspicuous », « prominent »), si leur texte se lit sans rien installer.
- BD TOPO du décor (`telechargements/ign_decor_baie_de_seine/bdtopo`) et OSM (`telechargements/osm_overpass/baie_de_seine_overpass.json`) : églises, châteaux, cheminées, torchères, châteaux d'eau, silos, phares, tours radar, ponts.
- Hauteurs : MNS et MNT du décor (2 m), LiDAR HD à 1 m de l'estuaire (`telechargements/ign_lidar_hd_seine_estuaire`), fenêtres à 0,5 m autour des amers (`telechargements/ign_lidar_hd_amers`) quand elles existent.
- Bibliothèque d'ETDEL : `bibliotheque_3d_ancienne` (un dossier par modèle) et `releves_amers` (listes et fiches) : dis pour chaque objet quel dossier le représente déjà, d'après la position de sa fiche, non d'après le seul nom.

## Fichier à rendre : `.claude\taches\amers_3d\seine.md`
En-tête « ETDEL © 2026 — … » en commentaire, puis une table, **une ligne par objet**, triée par tronçon puis par abscisse : nom ; tronçon et abscisse ; position Lambert Manche (x, y) ; source de la position ; hauteur avec sa nature (de la source, mesurée au MNS, ou inconnue) ; modèle de la bibliothèque qui le représente déjà (nom du dossier) ou « aucun » ; ce qu'il faut (mise à la charte d'un modèle existant, ou modélisation) ; priorité (se voit de la passerelle sur le chenal : oui ou non, d'après la distance et la hauteur). Seulement les amers et les bâtiments remarquables, les trois ponts compris (Normandie, Tancarville, Brotonne) ; pas le bâti générique, pas le mobilier, pas le balisage flottant ni les balises de rive.
Sous la table : ce que les sources ne permettent pas d'établir, puis les références (documents utilisés, puis documents utiles).

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `D:\CLAUDE_CODE\_SIMU\chantiers\seine`, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8` (shapely, numpy, pyogrio sans geopandas, rasterio, matplotlib ; n'installe rien) ; géodésie : `from pytheas.commun import geo`. Rien n'est inventé, aucun lieu placé de mémoire : chaque ligne a sa source ; une hauteur sans source ni mesure s'écrit « inconnue ». Aucune mention de l'outil de développement ni du travail par agents dans le fichier rendu.

## Compte rendu, 15 lignes au plus
Nombre d'objets par tronçon, combien ont déjà un modèle, combien sont à modéliser, les plus importants, ce qui est douteux. C'est ton message final.
