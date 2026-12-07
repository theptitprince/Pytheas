# Recherche : caractère du feu de la bouée cardinale nord Vergoyer Nord (FR000003192900003)

Consultation du 30/11/2026. Recherche documentaire seulement ; aucun fichier de code touché.

## Résultat en une ligne
Aucune source primaire (SHOM, Pub 114) n'a pu être lue. Le SHOM ne confirme donc pas VQ à 0,6 s. Seule OpenSeaMap a été lue : VQ, portée 5 M, sans période. Le caractère réel reste à établir.

## Sources

### 1. Livre des feux du SHOM (série A/C), Avis aux navigateurs, data.shom.fr
- Non trouvé. Aucune page publique indexée ni consultable sans compte donnant l'entrée de ce feu.
- Le WFS `services.data.shom.fr/INSPIRE/wfs` demande une authentification (HTTP 401) ; non contourné (règle : aucun compte).
- Les décisions de la DIRM Manche Est – Mer du Nord (dirm.memn) sont une piste (annexe « caractéristiques du balisage »), mais la seule trouvée (2024-62-0003, Oye plage) n'est pas la bonne et le PDF renvoie 403.
- Le jeu « Balisage maritime » du SHOM (VQ, SIGPER 0,6 s) n'a pas été revérifié ici ; il reste la donnée de l'utilisateur.

### 2. NGA Pub 114
- Non trouvé. Le serveur msi.nga.mil a répondu 503 à chaque essai (édition 2024 : `msi.nga.mil/api/publications/download?key=16694312%2FSFH00000%2FNIMA_LOL%2FPub114%2FUpdatedPub114bk.pdf&type=view`).
- Un PDF de 2012 (`highsea.cz/nga/Pub114bk.pdf`) est illisible par l'outil (flux compressés, tronqué) ; non exploité.
- Remarque : la Pub 114 ne liste en général que les aides flottantes majeures ; une bouée de banc comme Vergoyer N peut ne pas y figurer. À vérifier sur le PDF lu en entier.

### 3. OpenSeaMap / OSM
- Source : nœud OSM 2241141210, « Vergoyer N », lat 50,66242 / lon 1,371918.
  Requête Overpass publique (overpass-api.de, `node(around:30000,50.75,1.3)["seamark:name"~"Vergoyer",i]`), consultée le 30/11/2026.
- Tags : `seamark:light:character=VQ`, `seamark:light:colour=white`, `seamark:light:range=5`. Pas de `period`, pas de `group`, pas de `sequence`.
- Citation : « seamark:light:character=VQ ».
- Autres tags : cardinale nord, noir/jaune, pilier, marque de tête 2 cônes pointe en haut, racon groupe C, AIS MMSI 992271103, `seamark:source=AIS`.
- Historique (API 0.6, `/node/2241141210/history`) : 3 versions (2013-04-01, 2020-05-31, 2021-02-11) ; les tags de feu sont identiques dans les trois. Donc le VQ vient d'une saisie de 2013 (seapilot) ; la portée et la source « AIS » ne prouvent pas une lecture du Livre des feux.
- Pour comparaison, dans la même requête : Vergoyer E (cardinale est) VQ(3) 5 s portée 6 ; les autres sont des latérales Fl. Seule la période de la cardinale nord manque.

### 4. Portée nominale (VALNMR)
- OSM : 5 M (non sourcée). SHOM et Pub 114 : non trouvées.

## Caractère retenu
- Aucune source primaire lue ; le SHOM prime en principe, mais sa valeur n'a pas été obtenue ici.
- Provisoirement : VQ (continu), blanc, portée 5 M, d'après OSM et le jeu SHOM de l'utilisateur, tous deux en VQ.
- La période 0,6 s (100 éclats/min) n'est confirmée par aucune source lue. Un VQ cardinal nord est normalement continu (IALA : 80 à < 160 éclats/min, soit 120 en pratique, période 0,5 s) ; 100/min est cohérent avec la plage mais n'est pas la valeur usuelle de 120. À trancher sur le SHOM.

## Écarts
| Source | Caractère | Période | Séquence | Portée |
|---|---|---|---|---|
| SHOM (jeu Balisage maritime, donnée de l'utilisateur) | VQ | 0,6 s | non connue | non connue |
| Pub 114 | non trouvé | non trouvé | non trouvé | non trouvé |
| OpenSeaMap | VQ | absente | absente | 5 M |

Écart : OSM n'a aucune période, donc elle ne confirme ni n'infirme 0,6 s. Pas de contradiction de caractère entre les deux sources disponibles (VQ).

## Non trouvé
Livre des feux SHOM, entrée Pub 114, période et séquence réelles, portée SHOM. Pistes : décision DIRM MEMN sur Vergoyer N, NP 74 / Livre des feux série C lu en ligne, Pub 114 en PDF local, WFS SHOM par l'utilisateur.

## Références
Utilisées :
- OSM, nœud 2241141210 : https://www.openstreetmap.org/node/2241141210 ; historique : https://www.openstreetmap.org/api/0.6/node/2241141210/history
- Overpass API : https://overpass-api.de/api/interpreter
Utiles (non lues) :
- NGA Pub 114 : https://msi.nga.mil/Publications/WPI
- SHOM, Livre des feux et Avis aux navigateurs : https://diffusion.shom.fr
- DIRM Manche Est – Mer du Nord, décisions de balisage : https://www.dirm.memn.developpement-durable.gouv.fr
- IALA, R0110 éd. 5.0 (rythmes Q et VQ)

## Pub 114 locale (30/11/2026)
Pub 114 août 2026 (Monde/sources/telechargements/msi_nga/NGA_LoL_Pub114.pdf, lue par pdftotext) : aucune occurrence de Vergoyer ; aucune entrée (feu, bouée, RACON) dans un rayon de 20' autour de 50,65° N 1,3° E hors des feux fixes de la côte (Alprech n° 8844, Boulogne n° 8856 et suivants, Gris-Nez n° 8892). La Pub 114 ne liste donc pas cette bouée : ni caractère, ni période, ni portée, ni numéro. Les valeurs du SHOM (VQ, 0,6 s) et d'OSM (VQ, 5 M) ne sont ni confirmées ni contredites.
