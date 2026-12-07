Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`. Pars de son dernier commit : le raccord de Fable vient d'y passer. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_256_174.md`, `monde_plusieurs_bases.md`, `monde_raccord_256_174.md`, `monde_manche_telechargements.md` (#9 Hub'Eau) et `monde_seine.md` (les surfaces de marée dans le fleuve). Ensuite `docs/30_monde.md`, § 7.3.4, § 7.5.1, § 7.6.4 et les questions 47 et 48.

## Décision d'ETDEL (20/11/2026)
La Seine est de l'eau dans la base, avec sa marée, « comme la mer ou les ports ». Aujourd'hui :
- le trait de côte OSM ferme le fleuve à 0,364° E, et `base` et `base_seine_aval` y mettent de la terre à la PM95 ;
- les surfaces `maree/ZH.f32` et `PM95.f32` ne valent rien dans le fleuve (ZH à −4,99 m partout, marée de Honfleur à plat).

## À faire
1. **Niveaux du fleuve.**
   - Établis le zéro des hauteurs Hub'Eau. Le référentiel des stations Hub'Eau donne le système altimétrique et la cote de référence : ce sont des métadonnées du jeu #9 déjà accordé, une petite requête. À défaut, recoupe Honfleur avec le RAM du SHOM.
   - Tire de Hub'Eau, station par station, la PM95 (centile du mois si le coefficient n'y est pas, méthode dite et `# ESTIME`) et le ZH local (SHOM, RAM ou annuaire si la donnée est sur le disque ; sinon ce qui est sûr, et le reste dit).
   - Prolonge `ZH` et `PM95` le long du fleuve par interpolation le long de l'axe (`osm_overpass_seine_axe`), jusqu'au bord est de la tuile 9/256/174.
   - Hors du fleuve, les surfaces ne changent pas au bit.
2. **Eau de la base.**
   - `base_terre` prend l'eau du fleuve aux surfaces d'eau OSM (`natural=water` + `water=river`, ou `waterway=riverbank`) dans `base` et `base_seine_aval`, raccordée au trait de côte.
   - Les fonds viennent de `base_fonds` : le MNT de façade du SHOM s'il couvre le fleuve, sinon la cote du chenal de la carte, à plat (`# ESTIME`, source dite).
   - Les berges et les îles sont gardées.
   - `base` change donc : refais-la au transformateur exact (question 49), et chiffre ce que ça change.
3. **Chaîne.** Dans l'ordre :
   - `base_terre`, `base_fonds` (empreintes aux fiches) ;
   - dérivés et cellules, `XX3SEINE` en édition + 1 ;
   - une cellule pour `base_seine_aval` si les niveaux le permettent maintenant ;
   - `grilles`, `monde`, `donnees_moteur --monde`, `recette --monde`, `paquet --monde`.

   Deux passes aux mêmes octets, recette CONFORME, preuve passée. Lance `monde` en entier, pas `--tuile` : `--tuile` ne refait pas les voisines Sud, Ouest et Sud-Ouest d'une tuile changée, ce qui laisse une fente dans `terrain.glb` (journal `monde_raccord_256_174.md`). Si `monde` en entier dure trop, ajoute ces voisines au lot, et dis-le. Les maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire n'ont pas à changer : leurs cellules restent aux mêmes octets.
4. **Moteur.** Dis ce que le serveur de `chantiers\pyramide` donnerait comme hauteur d'eau et courant au milieu du fleuve vers Port-Jérôme (module de marée de Pytheas), sans rien y changer. Si c'est faux, décris le chantier à ouvrir côté Pytheas.
5. **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_174\seine_en_eau\` :
   - la tuile vue de haut ;
   - un profil des niveaux du fleuve (ZH, NM, PM95) de Honfleur au bord est ;
   - trois vues au plus.

Ne touche pas à `docs/`. Aucun téléchargement hors des métadonnées de Hub'Eau ; s'il manque une source, dis-le. N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance tout en avant-plan. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — la Seine en eau dans la base, avec sa marée : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_eau_maree.md`, 20 lignes au plus :
- le zéro de Hub'Eau, et les niveaux par station ;
- les surfaces de marée ;
- l'eau de la base ;
- les éditions des cellules ;
- monde, recette, preuve ;
- le moteur ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.
