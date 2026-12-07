# Monde, base de la baie de Seine — étape 3 : MNT de base terre-mer

Tâche confiée par la session principale du chantier `base` (plan validé par ETDEL le 15/11/2026). Agent du domaine : `monde_socle` (`D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`, à lire).

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base` du dépôt Monde). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`. Sources non versionnées : `D:\CLAUDE_CODE\_SIMU\Monde\sources` (`outils/chemins.py` : `SOURCES`).

À lire : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` § 7.3.4, § 7.3.6, § 7.5.1, § 7.6.4 ; la tâche mère `.claude\taches\monde_base_baie_de_seine.md` (règles), son journal `.claude\taches\journal\monde_base_baie_de_seine.md` et le rapport de l'étape 2 `.claude\taches\journal\monde_base_terre_mer.md` ; `config/zones/base.toml` ; `outils/monde_socle/base_terre.py` (étape 2 : mêmes conventions, à imiter) ; `outils/monde_s57/fonds.py` (`Grille`, `sources`, `epaisseur`, `combler`, `prolonger`, écriture du GeoTIFF, aperçus : à réemployer par import) ; `maree/evaluation.py` et `maree/ZH.json`, `PM95.json` (surfaces du ZH et de la PM du coefficient 95, grille de 1 500 m).

Acquis : `maitres/base/maitre.gpkg` porte les terres (`LNDARE_A`) et le trait de côte (`COALNE_L`) de la fenêtre, d'après OSM tel quel ; les ports sont fermés (à terre), la Seine est de la terre en amont de 0°21,8' E.

Sources du MNT, toutes sur le disque :
- **Relief** : `telechargements/ign_rge_alti/baie_de_seine/*.bil` (+ `.hdr`), RGE ALTI à 5 m, Lambert-93, 49 dalles de 10 km (2000 × 2000, flottants 32 bits), altitudes NGF-IGN69, −99999 sans donnée. Les bords de la donnée sont rééchantillonnés par le service : 6 270 valeurs entre −1000 et −50 m (mesuré) ; `fonds.sources` traite déjà ce défaut (lisière retirée, seuil −20 m).
- **Fonds** : MNT de façade Atlantique du SHOM **rapporté au niveau moyen** (`telechargements/shom_homonim_atlantique/MNT_FACADE_ATLANTIQUE_HOMONIM_NM.7z`, extrait sous `extrait/`, grille ASCII à 0,001° en WGS84 ; téléchargement en cours par la session principale : s'il n'est pas encore là, commence par le relief). Le niveau moyen du SHOM est le zéro du monde (§ 7.3.4) : aucune conversion. La version PBMA du même MNT est à côté (`extrait/MNT_FACADE_ATLANTIQUE_HOMONIM_PBMA/DONNEES/`).
- **Niveau moyen en IGN69** (pour ramener le relief au zéro du monde) : `telechargements/shom_ram/extrait/RAM_PACK/CSV/RAM.csv` (tabulations ; `ZH_Ref` = cote IGN69 du ZH, `NM` = niveau moyen au-dessus du ZH ; NM en IGN69 = `ZH_Ref` + `NM`). Sites rattachés de la fenêtre et de ses abords, lus par la session principale : Fécamp 0,525 ; Étretat 0,433 ; Le Havre 0,585 (valeur de la fiche du Havre) ; Balise A 0,53 ; Honfleur 0,651 ; Ouistreham 0,72 ; Arromanches 0,411 ; Antifer à lire. Il varie donc de 0,3 m le long de la côte : une surface, pas une valeur.

## À faire
Outil `outils/monde_socle/base_fonds.py` (`python -m outils.monde_socle.base_fonds`), qui écrit `maitres/base/mnt_maitre.tif` : m au-dessus du niveau moyen, float32, rectangle et pas de la fiche (`[emprise]`, `[mnt].pas_m` = 25 : 2 680 × 2 320 mailles), sans trou, au même format que les MNT maîtres des patchs (`fonds.py`).

1. **Fiche** `config/zones/base.toml` : ajouter à `[sources]` ce que l'étape emploie (relief, fonds, RAM), chaque ligne avec sa source, sa licence et sa date, comme les fiches des patchs.
2. **Terre** (mailles dont le centre est dans une `LNDARE_A`) : RGE ALTI ramené à la maille (moyenne des altitudes de la maille plutôt qu'un point : choisir et dire), moins le niveau moyen en IGN69 au point, tiré des sites rattachés des RAM par l'interpolation la plus simple qui redonne exactement la valeur de chaque site (inverse de la distance, par exemple ; `# ESTIME` avec sa méthode ; dire quels sites servent et la plage obtenue sur la fenêtre). Sans donnée à terre (bassins et fleuve qu'OSM ferme) : comblé depuis les mailles de terre voisines, comme `fonds.py`. La terre n'est jamais sous la PM du coefficient 95 du lieu (surface `maree/PM95.f32`) : le trait de côte y passe (§ 7.6.4).
3. **Mer** (le reste de la fenêtre) : MNT de façade au niveau moyen, rééchantillonné en bilinéaire ; sans donnée : comblé depuis les mailles en eau voisines ; l'eau ne dépasse jamais la PM du coefficient 95 du lieu.
4. Hors de la fenêtre mais dans le rectangle (un liseré, la fenêtre n'étant pas un rectangle en Lambert) : mêmes règles, terre et mer d'après OSM si c'est simple, sinon le dire ; pas de trou dans le fichier.
5. **Mêmes octets à la relance** (empreinte SHA-256 affichée, deux passes comparées).
6. **Contrôles** en fin de commande, arrêt à la première anomalie : aucune maille vide ; terre ≥ PM95 et eau ≤ PM95 en chaque maille ; part de chaque origine (RGE ALTI, MNT de façade, comblé terre, comblé mer, relevé à la PM95, rabaissé à la PM95), avec un seuil d'arrêt raisonnable sur le comblé (`# ESTIME`) ; altitudes en trois points connus (plateau de la Hève 49,5120° N 0,0689° E : 97,9 m IGN69 lu dans la dalle ; plage d'Ouistreham ; falaise d'Amont à Étretat).
7. **Mesures à donner dans le rapport** (non bloquantes) :
   - écart entre les deux versions du MNT de façade (NM − PBMA) sur la fenêtre : minimum, maximum, et valeur aux sites des RAM comparée à `PBMA − NM` des RAM (au Havre : −4,66 m) ;
   - écart du MNT de base aux MNT maîtres des patchs (`maitres/le_havre/mnt_maitre.tif`, `maitres/port_2000/mnt_maitre.tif`, pas de 5 m, lus seulement) : sur leurs mailles, hors du contour du patch puis dedans, terre et eau séparées (médiane, quantiles 5 et 95 %) ; et le long du contour de chaque patch ;
   - profondeur sous le ZH du lieu (surface `maree/ZH.f32`) : surface de l'estran (fond au-dessus du ZH en mer), plus grande profondeur ;
   - taille du fichier ; durée.
8. **Aperçus** dans `build/apercus/base/` (matplotlib `Agg`, aucune fenêtre) : `mnt.png`, fenêtre entière, relief ombré à terre et teintes de profondeur sous le ZH du lieu en mer, isobathes 0, 2, 5, 10, 20, 30 m tracées pour la lecture, trait de côte, graticule ; les mêmes cadrages qu'à l'étape 2 (estuaire, Le Havre–Antifer, Ouistreham–Orne) ; `mnt_origine.png` (d'où vient chaque maille) ; deux ou trois profils terre-mer (falaise du pays de Caux, plage de la côte de Nacre, travers de l'estuaire).
9. **Rapport** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_mnt.md` : ce qui a été fait, sorties des contrôles, mesures du point 7, choix, doutes, limites vues (qualité du MNT de façade près de la côte, dans l'estuaire, au pied des falaises ; ce que donne Antifer), ce qui devrait entrer dans la consigne, changements qu'il faudrait hors périmètre. Terminer par une liste de références.

## Règles
- Périmètre : `outils/monde_socle/base_fonds.py` (nouveau), `config/zones/base.toml` (table `[sources]`, et ce que l'étape exige), `maitres/base/mnt_maitre.tif`, `build/` de la copie de travail, le rapport. Ne pas modifier `outils/monde_socle/base_terre.py` ni le `maitre.gpkg` (étape 2, montrée à ETDEL) sans le dire ; rien dans `outils/monde_s57/`, `outils/monde_3d/`, `outils/monde_recette/`, les autres fiches et maîtres, `D:\CLAUDE_CODE\_SIMU\docs\`, `chantiers\3D`, `chantiers\geo_monde`. Les outils existants s'importent et s'appellent ; s'il leur faudrait un changement, l'écrire dans le rapport, ne pas le faire.
- Aucun téléchargement, aucun commit, aucune fenêtre ouverte à l'écran. Ne pas toucher à `sources/registre.csv` ni à `outils/monde_socle/telecharger.py` (la session principale s'en occupe).
- Le moins de code possible : réemployer `fonds.py` par import, pas d'option ni d'abstraction qu'on ne demande pas. En-tête « ETDEL © 2026 — <rôle du fichier> », identifiants en français sans accents, commentaires en français, aucune mention de l'outil de développement. Chaque constante : sa source en commentaire ou `# ESTIME` avec sa méthode. Rien n'est inventé.
- On ne retouche jamais une sortie : on corrige l'outil ou la fiche et on relance.
- Lancer l'outil deux fois et comparer les empreintes avant de rendre la main ; regarder les aperçus produits (lecture d'image) et dire ce qu'on y voit d'anormal.

## Terminé quand
`python -m outils.monde_socle.base_fonds` produit le MNT et les aperçus, passe ses contrôles, donne les mêmes octets à la relance, et le rapport est écrit avec les mesures.

## Références
Documents utilisés : `docs/30_monde.md` § 7.3.4, § 7.3.6, § 7.5.1, § 7.6.4 ; `.claude/taches/monde_base_baie_de_seine.md`, son journal, `journal/monde_base_terre_mer.md`.
Documents utiles : `outils/monde_s57/fonds.py`, `outils/monde_socle/base_terre.py`, `maree/evaluation.py`, `config/zones/le_havre.toml` (`[niveaux]`, `[sources]`).
