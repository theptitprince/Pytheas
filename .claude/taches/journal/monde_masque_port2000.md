<!-- ETDEL © 2026 — compte rendu de la tâche monde_masque_port2000 (agent monde_socle, diagnostic) -->
# Port 2000 : 1,24 ha d'eau hors des plans d'eau (diagnostic, 25/11/2026)

**En bref.** Les 1,24 ha sont la tête Ouest du sas de la Citadelle et le fond Est du bassin de la Manche, de l'eau de **marée**. Elles sont dans le maître `le_havre`, pas dans `port_2000`. Elles sont laissées seules parce que la zone de PDM-PLANS-0001 coupe le bassin de la Manche et prend 3,78 ha de son eau. Ce plan est tenu à PM − 0,50 m, ce qui est faux sur cette eau. Le vrai défaut est donc la zone du plan, pas les 1,24 ha. Rien n'est modifié, rien n'est commité, la chaîne n'est pas lancée.

## 1. La tache
- C'est `masque-001` de `build/monde/plans_eau.json` : 1,24 ha (12 354 m²), emprise 604 759–604 959 / 471 612–471 715, 34 sommets. Les valeurs sont celles de `build/monde/plans_eau.json` à `chantier/3D` 9429883.
- Origine : le masque d'abri de `maree_cours_eau.plans_eau`. Ce n'est ni une grille ni un niveau : c'est l'eau des maîtres, moins la mer de la base, moins les plans, moins le couloir de la Seine. Il met le courant à 0 (`FACTEUR_MASQUE`) et laisse la hauteur à la marée de la grille.
- Maître : `le_havre`. Toute la tache est dans l'emprise de `le_havre` (1,235 ha d'eau). Elle n'a aucune surface dans `port_2000` ni dans `havre_bassins`.
- Elle n'est ni dans la mer de la base (à 1 233 m), ni dans un plan.
- Elle est isolée par les bords de la zone de PDM-PLANS-0001 :
  - ses côtés droits à y = 471 612 et y = 471 715 sont les arêtes du cran de la zone ;
  - elle touche PDM-PLANS-0001 et PDM-PLANS-0003 (distance 0).

## 2. Ce que c'est (source : OSM, extrait Geofabrik du 02/11/2026)
- 11 639 m² : le **bassin de la Manche** (way/48502075, natural=water, waterway=dock, 25,08 ha en tout), de l'eau navigable, de marée. `le_havre.toml` : « le bassin de la Manche à −3,68 m », « poste transmanche » (ducs-d'Albe à x = 604 800), `docs/30_monde.md` § 7.4 : « le bassin de la Manche … navigué en commerce ».
- 688 m² : la partie de la chambre OSM « Sas de la Citadelle » (way/74543521) à l'Ouest de la porte Ouest (way/1300045595, PDM-PORTE-0003). C'est la tête Ouest, que la décision d'ETDEL du 18/11/2026 laisse à `le_havre`.
- Ce n'est ni une darse, ni une forme de radoub (la forme n° 3 est à 20 m, hors maîtres), ni une souille, ni un artefact de contour.

## 3. De quel côté elle doit aller : la mer à marée
Sources qui tranchent :
- PDM-PORTE-0003 : `entre = ["PDM-PLANS-0003", "mer"]`. L'eau juste à l'Ouest de la porte est, par construction, la « mer ».
- `port_2000.toml`, plan PDM-PLANS-0002 : « la tête Ouest du sas suit la marée ».
- § 7.6.6 et Q68 : un plan tenu prend sa cote à la porte « mer » ; l'eau de la mer n'est pas un plan.
- L'eau qui est le bassin de la Manche reste à `le_havre` et suit la grille de marée comme les 19,96 ha de `masque-002`, qui sont le reste du même bassin.

Ni plan existant, ni terre. Aujourd'hui elle est déjà de la mer à marée avec courant éteint, comme le reste du bassin ; elle est seule dans la liste des masques parce que son voisin est pris par un plan.

## 4. Le vrai défaut : PDM-PLANS-0001 prend de l'eau de `le_havre`
- La zone de PDM-PLANS-0001 (`port_2000.toml`, sommets x = 604 788,60) déborde sur le territoire de `le_havre`. Elle couvre **3,78 ha d'eau de `le_havre`** : 36 974 m² dans le rectangle 604 789–605 024 / 471 398–471 612, plus 717 m² et 84 m² juste au Nord de y = 471 715. C'est l'eau du bassin de la Manche devant le poste transmanche, par où passe la ligne de ducs-d'Albe du poste (x = 604 800, y 471 380 à 471 640, `le_havre.toml` l. 598).
- Résultat : sur 39 278 m² du bassin de la Manche (way/48502075), le moteur applique le régime d'écluse (niveau tenu à PM − 0,50 m, cote prise à PDM-PORTE-0001). L'eau du poste transmanche cesse de suivre la marée.
- Les commentaires de la fiche disent « sommets à terre ou hors du patch, qui ne coupent aucune autre eau du patch » : vrai pour `port_2000`, faux pour `le_havre`.
- Le contrôle d'avant (journal `monde_plans_eau_havre.md`) n'a regardé que la couche de `port_2000`. `monde_maree_plans_eau.md` signale déjà ces « restes de 1,2 et 0,6 ha » comme non traités.
- Autres plans : aucun autre ne déborde sur l'eau d'un autre maître. Pour les six plans des fiches, l'eau d'un maître qui est hors de l'emprise de sa propre fiche vaut 0 sauf ces 3,78 ha.

## 5. Plus petite correction (non appliquée)
**Proposée.** Dans `outils/monde_socle/maree_cours_eau.py`, `plans_eau`, avant l'union avec le `prolongement`, la zone est coupée à l'emprise de son maître, sans toucher le `prolongement` (le canal de Tancarville est hors de l'emprise de `havre_bassins`) :

```python
zone = shapely.Polygon(p["zone"]).intersection(shapely.Polygon(f["emprise"]["contour"]))
# garder les morceaux qui touchent l'eau du maître ; un morceau de terre seule (825 m² à 604 969–605 031 / 471 586–471 612) est écarté
```

Essai en mémoire, couloirs vides, sans écrire (même méthode avant et après) :
- PDM-PLANS-0001 276,01 → 125,83 ha. La différence est de la terre et de l'eau de `le_havre` hors du patch. Aucune eau de `port_2000` n'est retirée.
- PDM-PLANS-0003 0,94 → 0,92 ha (0,02 ha de terre hors patch).
- Les plans HBF et le bief sont inchangés.
- `masque-001` (1,24 ha) disparaît, absorbé : `masque-002` passe de 420,74 à 425,88 ha. Les 3,78 ha et les 1,24 ha rejoignent le reste du bassin de la Manche.

Fichiers touchés :
- `outils/monde_socle/maree_cours_eau.py` (une ligne et sa note dans l'en-tête, § plans d'eau) ;
- `maree/plans_eau.json` et `build/monde/plans_eau.json`, par la chaîne. `fleuves.json` ne change pas ;
- `docs/30_monde.md` : une question ou une phrase au § 7.6.6, hors du dépôt Monde, à l'agent principal.

**Autre voie** : changer les sommets de `zone` de PDM-PLANS-0001 dans `port_2000.toml` pour qu'ils suivent le contour du patch. Fiche de `monde_s57`, plus de sommets à refaire, et chaque zone à venir reprendrait le risque. Je ne la propose pas.

## 6. Ce qui reste incertain
- Je n'ai pas rejoué le moteur : l'effet du régime d'écluse sur le bassin de la Manche vient de la lecture de `maree_monde.py`, où le plan s'applique à tout point dans son contour.
- Non vérifié : l'ouverture réelle du bassin de la Manche à la marée. Les fiches et la procédure disent « navigué, bassin de marée » ; aucune cote n'a été relue.
- Scripts du scratchpad système : `diag1.py` à `diag9.py`, hors de la copie.

## Références
Documents utilisés :
- tâche `.claude/taches/monde_masque_port2000.md` ; journaux `monde_plans_eau_havre.md`, `monde_canal_tancarville.md`, `monde_maree_plans_eau.md` ;
- `docs/30_monde.md` : § 7.6.6, § 7.7.1, questions 68 à 70 ;
- `outils/monde_socle/maree_cours_eau.py` (`plans_eau`, `mer_de_base`, `eau_maitre`) ; `build/monde/plans_eau.json` ;
- fiches `port_2000.toml` (plans et portes), `le_havre.toml` ; OSM, extrait Geofabrik du 02/11/2026 (way/48502075, way/74543521, way/1300045595) ;
- Pytheas `pytheas/serveur/environnement/maree_monde.py` (masques, plans).

Documents utiles :
- la cellule S-57 XX5P2000 et la carte 04-LeHavre-Caen, pour confirmer la sonde du bassin de la Manche.
