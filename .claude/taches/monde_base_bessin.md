# Monde, base — extension, étape B : fenêtre pilote Barfleur–Bessin et contrôle de couture

Tâche confiée par la session principale du chantier `base`. Agents du domaine : `monde_socle` et `monde_s57`. Plan validé par ETDEL le 15/11/2026 : la fenêtre B1 (Barfleur–Bessin, 1°18' O à 0°24' O, 49°15' à 49°45' N, voisine Ouest de la baie de Seine) est le pilote de l'extension ; elle lui est montrée avant les autres.

## Contexte
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base` (branche `chantier/base`, tête `0e9caf7`, avec les changements non commités de l'étape A : outils à plusieurs fenêtres, onze fiches `config/zones/base_*.toml`, deux téléchargements, registre). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8` (geopandas absent).

À lire : les rapports `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_extension_outils.md` (étape A), `monde_base_extension_preparation.md`, `monde_base_estran.md` (ce qu'ETDEL a relevé sur l'estran, et la méthode de superposition sur les cartes du SHOM), `monde_base_baie_de_seine.md` ; `config/zones/base_bessin.toml` et `base.toml` ; `outils/monde_socle/base_terre.py`, `base_fonds.py` ; `outils/monde_s57/derives.py`, `exporteur.py`, `apercu.py` (à appeler, pas à modifier) ; `docs/30_monde.md` § 7.5.1, § 7.8.2, § 7.8.3, § 7.10.1.

La session principale rejoue en ce moment la baie de Seine (`base_terre`, `base_fonds` pour la zone `base`) : ne touche pas à `maitres/base/` ni à `build/apercus/base/`.

## À faire
1. **Produire la fenêtre `base_bessin`**, dans l'ordre : `python -m outils.monde_socle.base_terre --zone base_bessin`, `python -m outils.monde_socle.base_fonds --zone base_bessin` (reporter l'empreinte du MNT dans `[mnt].empreinte` de la fiche), `python -m outils.monde_s57.derives --zone base_bessin`, `exporteur --zone base_bessin`, `apercu --zone base_bessin`. Les commandes longues en arrière-plan. Tous les contrôles des outils doivent passer tels quels, dont les raccords de couverture avec `XX3SEINE.000` (même bande, bord commun, aucun recouvrement). Compléter la fiche de ce que la relecture demande, chaque valeur sourcée : `[apercus]` et `[relecture]` (cadrages : baie des Veys et Grandcamp, Saint-Vaast et Barfleur, Port-en-Bessin et Arromanches ; trois points connus pris dans OSM avec l'altitude lue dans la dalle ; deux ou trois profils terre-mer).
2. **Deux passes** : relancer la chaîne ; mêmes octets pour `maitres/base_bessin/maitre.gpkg`, `mnt_maitre.tif` et `XX3BESIN.000`.
3. **Contrôle de couture** entre deux fenêtres voisines : un outil nouveau, petit, `outils/monde_socle/base_couture.py` (`python -m outils.monde_socle.base_couture <zone_a> <zone_b>`), qui lit les deux maîtres, les deux MNT, les deux dérivés et dit, le long du bord commun :
   - terres et côtes : les terres coupées par le bord se raccordent (mêmes points du trait de côte sur le bord, à 1 cm) ; aucune terre d'un côté face à de l'eau de l'autre ;
   - MNT : dans le recouvrement des deux rectangles, écart maille à maille, en mer (attendu : nul) et à terre (attendu : quelques centimètres, le niveau moyen étant interpolé entre des sites différents) : médiane, maximum ;
   - carte : de part et d'autre du bord, chaque isobathe qui arrive sur le bord d'un côté a son pendant de l'autre (distance entre les deux bouts), et les tranches de profondeur (`DRVAL1`, `DRVAL2`) se correspondent tronçon par tronçon du bord ; estran compris ;
   - sondes : distance de la sonde la plus proche du bord, de chaque côté.
   Seuils bloquants là où l'attendu est exact (terres, côtes, MNT en mer), listes là où il ne l'est pas ; chaque seuil `# ESTIME` avec sa méthode. Le lancer sur `base` et `base_bessin`, et donner sa sortie.
4. **Ce que la fenêtre montre**, à mesurer et à dire (sans rien corriger) : nombre de terres, d'îles (Saint-Marcouf, autres), longueur de côte ; état des ports (Cherbourg est hors de cette fenêtre ; Barfleur, Saint-Vaast, Carentan, Isigny, Grandcamp, Port-en-Bessin, Courseulles : fermés par le trait de côte ou ouverts) ; jusqu'où le trait de côte OSM remonte la Vire, la Douve et la Taute en baie des Veys ; surfaces d'estran (MNT brut, cellule), terres relevées à la PM95 (marais du Cotentin et du Bessin : surface), origine des mailles ; taille de la cellule, nombres d'objets, durée de chaque outil (le relief fusionne maintenant deux dossiers de dalles : dire si `base_fonds` est devenu lent).
5. **L'estran contre la carte du SHOM** (ETDEL y est attentif : rapport `monde_base_estran.md`) : pour la baie des Veys et pour Saint-Vaast–Barfleur, une superposition de la limite d'estran de la cellule sur la carte du SHOM la plus détaillée des MBTiles d'ETDEL (`Monde\sources\etdel\cartes_shom` ; contrôle visuel permis, § 7.4.2 ; méthode et scripts de l'agent précédent dans le rapport cité, à refaire à ta façon hors du dépôt). Regarde-les (lecture d'image) et dis, secteur par secteur, si l'estran dépasse, manque ou tombe juste, et de combien à vue.
6. **Vues** dans `build/apercus/base_bessin/` : celles des outils (`terre_mer*.png`, `mnt*.png`, `cellule_u3*.png`) et les deux superpositions (`estran_shom_*.png`). Regarde-les toutes et dis ce qui est anormal.
7. **Rapport** dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_bessin.md`, terminé par une liste de références.

## Règles
- Périmètre : `config/zones/base_bessin.toml`, `outils/monde_socle/base_couture.py` (nouveau), `maitres/base_bessin/`, `build/`, le rapport. Si `base_terre.py` ou `base_fonds.py` ont un défaut que la fenêtre révèle, corrige-le au plus juste et dis-le, en vérifiant que la baie de Seine garde ses empreintes (`maitre.gpkg` `c0776005…2346`, MNT `af6a04d9…bc29d` ; attends pour cela que le rejeu de la session principale soit fini : il écrit dans `maitres/base/`). Rien dans `outils/monde_s57/`, `outils/monde_3d/`, `outils/monde_recette/`, `maree/`, les autres fiches et maîtres, `D:\CLAUDE_CODE\_SIMU\docs\`, les autres chantiers : s'il y faudrait un changement, écris quoi et où, ne le fais pas.
- Aucun téléchargement, aucun commit, aucun `git stash`, aucun changement de branche, aucune fenêtre à l'écran (OpenCPN n'est pas lancé).
- Pas de généralisation de la bande 3 (`[derives].rang` absent). On ne retouche jamais une sortie.
- Le moins de code possible ; en-tête « ETDEL © 2026 — <rôle> », identifiants en français sans accents, aucune mention de l'outil de développement ; chaque constante avec sa source ou `# ESTIME` ; rien n'est inventé. Les cartes du SHOM servent au contrôle visuel seulement : rien n'en est recopié dans un fichier versionné.

## Terminé quand
La fenêtre `base_bessin` est produite aux mêmes octets en deux passes, sa cellule relue par GDAL et raccordée à `XX3SEINE`, la couture avec la baie de Seine contrôlée par l'outil, l'estran confronté à la carte, les vues regardées, le rapport écrit.

## Références
Documents utilisés : journaux `monde_base_extension_outils.md`, `monde_base_extension_preparation.md`, `monde_base_estran.md`, `monde_base_baie_de_seine.md` ; `docs/30_monde.md` § 7.5.1, § 7.8, § 7.10.1 ; `docs/90_organisation.md` § 14.6.
Documents utiles : `outils/monde_socle/base_terre.py`, `base_fonds.py` ; `outils/monde_s57/derives.py`, `exporteur.py`, `apercu.py`.
