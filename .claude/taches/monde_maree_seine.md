Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie Monde `D:\CLAUDE_CODE\_SIMU\chantiers\maree_seine`, branche `chantier/maree_seine`, coupée de `chantier/3D` (48a0b03). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis ta copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`. Toutes tes commandes git en `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_seine`.

Ta copie n'a pas de `build\` (hors git) ; les sources sont partagées (`outils/chemins.py` : `Monde\sources`, lecture seule). Monde de départ : `D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde\monde\manche` est le monde 5fd0733d1a04, produit depuis 48a0b03 (ta tête) : copie-le dans ton `build\monde\` (ne le modifie pas sur place). S'il te faut d'autres parties de `build\` pour `paquet --monde` ou `donnees_moteur --monde`, régénère-les dans ta copie, ou copie-les de `chantiers\3D\build\` sans rien y écrire, en vérifiant qu'elles sont bien celles de 48a0b03 ; dis ce que tu as fait.

## À lire d'abord
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`.
- `docs/30_monde.md` : § 7.3.4 (dans la Seine, ZH = cote marine du Havre), § 7.5.2 (cours d'eau : partie simulée, décor, données en amont), § 7.6.6, § 7.7 (marée), § 7.12.1 (fichiers livrés, dont `maree/` et `plans_eau.json`), questions 47 à 50. Plus de 200 ko : lis par morceaux.
- `docs/10_physique.md` § 5.8 (plans d'eau à régime propre, masques de courant).
- **Contrat de la marée d'un monde** : compte rendu de la tâche A, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_monde.md`, et le moteur qui le lit : `D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde\pytheas\commun\maree.py` (lecture seule). Tes fichiers doivent être lus tels quels par ce moteur.
- Journaux, dans `.claude\taches\journal\` : `monde_seine_eau_maree.md` (zéro de Hub'Eau, niveaux par station) et `monde_manche_telechargements.md` (#9 Hub'Eau ; CurviSeine écarté).

## Contrat (tâche A, 3c089fe, à respecter au champ près)
- `maree/VE|ME` et `maree/ports.json` : tels qu'aujourd'hui dans `chantiers\3D\maree\`.
- `maree/fleuves.json` : `{"format": "maree_fleuves", "version": 1, "periode_s": 44700, "harmoniques": [0, 1, 2, 3, 4, 5, 6], "coefficients": {"ME": 45, "VE": 95}, "fleuves": [{"nom", "noeuds": [{"x", "y", "demi_largeur_m", "ME": {"hauteur": 7 × [re, im], "courant": 7 × [re, im]}, "VE": {…}}]}]}`. Rang 0 = niveau moyen propre (m NM) et courant moyen (débit du fleuve). Nœuds de l'aval vers l'amont ; courant positif vers l'amont ; le premier nœud est en mer, avec les valeurs de la grille VE/ME en ce point. Au plus 90° de phase entre nœuds voisins sur chaque terme de plus de 1 cm (refusé au chargement sinon) ; `demi_largeur_m` borne le couloir du fleuve. Lecture : `Fleuve.depuis_dict` de `chantiers\maree_monde\pytheas\commun\maree.py`.
- `plans_eau.json` (racine du monde, format 1, Lambert Manche) : `{"format": 1, "plans": [{"id", "regime": "niveau_fixe" + "niveau_m" (m NM) | "ecluse" + "porte": [x, y] (côté marée) | "maree", "contour": [[x, y], …]}], "masques": [{"id", "facteur" (0 à 1), "bordure_m", "contour"}]}`. Lecture : `chantiers\maree_monde\pytheas\serveur\environnement\maree_monde.py`.
- Vérifie la lecture par ce moteur : `PYTHEAS_MAREE_ESSAI=<ton dossier maree>` et le monde `chantiers\maree_monde\monde\manche` (lecture seule ; essais à la manière de `chantiers\maree_monde\essais_maree\essais.py`, sans rien écrire dans cette copie).

## Ordre et décisions d'ETDEL
- 21/11/2026 : « Ouvre côté Pytheas le chantier de la marée et du courant du fleuve » ; puis « enchaîne tout le chantier marée ».
- Modèle (10/11/2026, § 7.7) : VE (95) et ME (45) en boucle de 12 h 25, six termes, coefficient par interpolation, heure-marée depuis la PM de Brest, sans date. La Seine entre dans ce même format.
- Cours d'eau (21/11/2026, § 7.5.2) : seule la partie naviguée en commerce par des navires de 50 m est simulée (hauteur et courant) ; le reste est du décor qui suit la marée, sans courant ; le calcul peut prendre des données en amont, hors du monde (volume de marée jusqu'à Poses).
- Plans d'eau tenus par une écluse (canal de Caen à la mer ; bassins à flot) : régime propre, pas des fleuves.

## À faire
1. **`maree/` dans le paquet du monde** (`paquet --monde`, § 7.12.1) : `VE`, `ME`, `ZH`, `PM95`, `ports.json`, et les fichiers du fleuve et des plans d'eau ci-dessous, au manifeste. Deux passes aux mêmes octets.
2. **Seine, partie simulée** (de l'embouchure jusqu'à la limite de la partie simulée ; le classement des cours d'eau, en cours chez l'orchestrateur du monde, la fixera dans `[eau]` des fiches sous une clé non encore choisie : lis-la si elle existe à ta date, sinon défaut jusqu'à 0°42,19' E, bord Est de la tuile 9/256/174, Port-Jérôme, fenêtre `base_seine_aval` ; écris ta chaîne pour qu'elle prenne cette clé sans changement) : des nœuds sur l'axe OSM, au format du contrat.
   - **Hauteur** : amplitudes VE et ME à six termes et niveau moyen propre de chaque nœud, ajustés sur une journée VE et une journée ME des marégraphes Hub'Eau de HAROPA (série du 21/10 au 20/11/2026 déjà téléchargée, #9 ; zéro = cote marine du Havre). Choisis des journées proches des coefficients 95 et 45, et dis-les. Une station est écartée de l'ajustement et prédite par interpolation, pour contrôle.
   - **Courant le long de l'axe** : estimation par continuité, `# ESTIME`. Débit à une section = débit du fleuve − variation du volume en amont de la section ; ce volume court jusqu'à Poses, hors du monde : niveaux interpolés entre les stations et largeurs des surfaces d'eau OSM en amont. Vitesse = débit / section mouillée (largeur OSM × profondeur des fonds du monde là où ils existent ; en amont, méthode à dire). Dis le débit du fleuve pendant les journées retenues et sa source (Hub'Eau Hydrométrie, Poses ou Vernon). Aucun téléchargement sans licence ouverte vérifiée et inscription au registre (accord d'ETDEL du 20/11/2026, Manche, sans compte).
   - **Raccord avec la mer** : à l'embouchure, le premier nœud prend la valeur de la grille VE/ME (continuité).
   - Le reste des cours d'eau en eau dans la base (Risle, Touques, Orne, Dives…) : du décor qui suit la marée de la grille, sans nœud ni courant, sauf ce qui est classé simulé dans les fiches à la date de ta tâche ; dis ce que tu as trouvé.
3. **`plans_eau.json`** (format du contrat) : depuis la couche `plans_eau` des maîtres (Port 2000 : sas et bassins de la fiche `port_2000.toml`, `[[plans_eau]]`) et depuis `[eau].biefs` des fiches `base` et `base_caen` (canal de Caen à la mer, 3,40 m IGN69, ramené au NM par le module géo). Masques d'atténuation du courant pour les bassins (§ 5.8). Lecture seule des fiches : un autre agent peut toucher à `[eau]` de `base` et `base_caen`.
4. **Contrôles d'acceptation** (images dans `D:\CLAUDE_CODE\_SIMU\captures\maree_seine\`) :
   - à chaque station, courbe prédite face à observée sur les deux journées : heure et hauteur de PM et de BM, flot court, tenue du plein ;
   - la station écartée, prédite par interpolation ;
   - BM vers −2,7 m NM à Port-Jérôme (s'il est dans la partie simulée ; sinon à la station la plus en amont, comparé à l'observé) ;
   - un courant non nul qui se renverse, le long de l'axe ;
   - PM95 des nœuds cohérente avec `maree/PM95.f32` (refaite par `maree_fleuve.py`) ;
   - canal de Caen à son niveau, quelle que soit la marée ;
   - évaluation par le moteur de la tâche A (`chantiers\maree_monde`, lecture seule) de tes fichiers, à quelques points : mêmes valeurs que ton outil.
   - `monde --controle`, recette et preuve du monde passées.

## Fichiers et limites
- Outils à toi : `outils/monde_socle/maree_*.py` (dont `maree_fleuve.py`) et un outil neuf si besoin dans `outils/monde_socle/` ; le passage de `maree/` et `plans_eau.json` dans `paquet --monde` et `donnees_moteur` au plus petit, à lister ligne à ligne.
- Fiches de `config/` en lecture seule ; s'il faut y écrire (limite de la partie simulée, par exemple), dis-le dans le compte rendu au lieu de le changer. D'autres copies Monde (classement des cours d'eau ; voies nord et sud) ajouteront des fenêtres de base à `config/monde.toml`, des fiches neuves et des `[eau]` : ta chaîne doit les prendre sans changement, vers Cherbourg et Dunkerque (aucune liste de fiches ou de fenêtres codée en dur). Le zéro des sondes du canal de Caen peut changer : prends le niveau du bief depuis `[eau].biefs` (`niveau_ign69`), jamais d'un zéro de sonde.
- N'écris que dans ta copie, `captures\maree_seine\` et le scratchpad ; jamais dans `chantiers\3D` ni dans `chantiers\maree_monde`. Pas de `docs/`. Ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_seine`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — marée de la Seine et plans d'eau : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucune donnée de monde ni source dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_maree_seine.md`, 30 lignes au plus : journées et débit retenus, nœuds, ajustement (résidus par station), courant et méthode, plans d'eau, contrôles et images, ce qui manque, commit. Termine par les références. Réponse finale : cinq lignes.
