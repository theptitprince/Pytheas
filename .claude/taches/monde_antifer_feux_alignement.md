Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.3.4 (hauteurs au-dessus de la PM95), § 7.4 (sources et ordre de préférence), § 7.6.5, § 7.8.1 étapes 6 et 7, question ouverte 63). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`). **Lecture seule** : aucune écriture dans `maitres/`, `config/`, `outils/`, `build/`, aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus ; scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\feux\`. Aucun téléchargement. N'arrête que tes processus.

Lis d'abord `.claude\taches\journal\monde_antifer_recette_ecarts.md` (échec 1), `monde_antifer_gel3.md`, `monde_antifer_navigation.md`, `monde_antifer_terre.md`.

## But
Préparer la correction des foyers des feux de l'alignement d'Antifer (ANT-LIGHTS-0029, postérieur, et -0030, antérieur), qui sont aujourd'hui 9,6 et 5,9 m au-dessus du sommet de leurs tours, mesuré au LiDAR HD (128,4 et 110,3 m NM). Décision de l'orchestrateur général (question 63) : un foyer ne peut pas être au-dessus de sa tour ; la mesure prime sur la valeur publiée ; lire le HEIGHT au ZH est écarté.

## À faire
1. **Élévation au SHOM.** Cherche l'élévation de ces deux feux dans les sources que la procédure admet devant la Pub 114 :
   - la carte et l'ENC du SHOM de la collection fournie par ETDEL (caractère porté sur la carte : cherche dans `Monde\sources` et au registre `sources/registre.csv`, et regarde la carte recalée de la fiche, `[fonds.carte]`) ;
   - le jeu SHOM Balisage maritime (`shom_balisage`), dont tu donnes le champ de hauteur et son repère ;
   - le Livre des feux, s'il est au registre.
   Pour chaque source, donne la valeur, son repère vertical, la cote NM qui en découle à Antifer (ZH −4,56, PM95 3,24), et dis si elle est compatible avec la tour (foyer sous le sommet mesuré). La carte peut porter « 135m » ou une autre valeur : lis-la sur l'image et cite-la.
2. **Sinon, la valeur estimée.** Pose le foyer sous le sommet mesuré. Hauteur de la lanterne, dans cet ordre : lue sur le modèle de la tour (`banque/remarquables/feu_alignement_antifer_*.glb` et `.json`) ; sinon mesurée sur la BD ORTHO à 20 cm ; sinon une demi-lanterne, dite. Écris la méthode en clair. Donne la cote NM du foyer et le `HEIGHT` de la cellule, rapporté à la PM95 d'Antifer.
3. **Alignement.** Calcule le relèvement de la droite qui joint les deux foyers, en position, et compare-le à l'alignement de la carte (127,5°, fiche `[navigation]`). Le relèvement est horizontal et ne dépend pas des hauteurs : vérifie que les positions ne bougent pas. Dis aussi si la différence de hauteur des deux foyers reste du bon signe pour un alignement : le feu postérieur plus haut que l'antérieur.
4. **Où se fait la correction, sans la faire.** Nomme la clé de fiche ou le champ du maître que `navigation.py` lit pour la hauteur de ces feux, l'ordre de rejeu (`navigation --ecraser`, puis `terre --ecraser`, `fonds`, `derives`, `exporteur`, monde) et ce qui changera : maître, `balisage.json`, XX5ANTIF, tuiles.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_feux_alignement.md` :
- un tableau par feu : sources, valeur, repère, cote NM, compatibilité ;
- la valeur retenue et sa méthode ;
- l'alignement ;
- la correction préparée ;
- puis la liste des références (documents utilisés, puis documents utiles).
