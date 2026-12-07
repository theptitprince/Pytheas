Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.8.4, § 7.8.5 et § 7.12.1). Lis ensuite `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_balisage_3d.md` (ton compte rendu de l'étape 6) et `monde_le_havre_balisage_gel3.md` (compte rendu de l'agent `monde_s57`, point 10 et « Non fait »). Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`). Aucun commit, aucun push.

## But
Le maître du Havre porte depuis le 12/11/2026 deux aides **hors du contour du patch**, entrées sur décision d'ETDEL parce qu'elles servent dans la zone (« de toute façon, une fois validée on fera tout le port donc ils rentreront dans les futurs patchs ») ; la fiche les nomme dans `[navigation.hors_patch]` :
- le **feu postérieur de l'alignement 106,8°** : amer `LHV-LNDMRK-0002` (605744,90 / 470826,80) et ses feux `LHV-LIGHTS-0030`, `-0031`, dans le rectangle de la zone ;
- le **feu directionnel du bassin René Coty** : balise `LHV-BCNSPP-0002` (606605,35 / 469705,05) et ses feux `LHV-LIGHTS-0027` à `-0029` (vert 118–119°, blanc 119–120°, rouge 120–121°), à 605 m à l'Est du rectangle de la zone, donc hors de la grille du MNT maître et sans tuile.

Le monde 3D et les données du moteur doivent les porter : leurs feux doivent se voir de la passerelle. C'est provisoire : le moins de code possible.

## Constat de l'agent principal
- `python -m outils.monde_3d.donnees_moteur --zone le_havre` s'arrête : `donnees_moteur.py`, ligne 206, `fond = float(mnt[fichier.index(o["x"], o["y"])])` → `IndexError: index 658 is out of bounds for axis 0 with size 600` (la balise de René Coty est hors de la grille).
- `python -m outils.monde_3d.generer --zone le_havre` n'a pas été relancé sur ce maître.

## À faire
1. **`donnees_moteur.py`** : une balise hors de la grille du MNT n'a pas de fond lu ; son pied se déduit de la cote de son foyer comme pour les autres, sans le contrôle « en l'air », et la sortie le dit (liste des aides hors du terrain). `balisage.json` porte la balise, ses trois feux et leurs secteurs (relèvement grille = vrai − convergence, à sa position). Contrôles adaptés, sans en affaiblir aucun pour les objets du patch.
2. **`generer.py`** : le pylône postérieur est un fût du sol à son sommet, comme `LHV-LNDMRK-0001`, dans la tuile où il tombe ; dis laquelle et sur quel sol (hors du patch le terrain vient des sources, sans retouche). La balise de René Coty n'a pas de tuile : rien dans les tuiles, elle n'existe que par `balisage.json` ; dis ce que le poste en montrera (modèle de la banque le plus proche, posé sans terrain dessous).
3. **Sorties** : `generer --zone le_havre` puis `donnees_moteur --zone le_havre`, codes 0, sortie réelle des contrôles dans le compte rendu. Vues de contrôle regardées (`build/apercus/le_havre/`), dont une vers l'Est depuis la passe, où l'on doit voir le pylône postérieur derrière le pylône antérieur (à ajouter à `[vues_3d]` de la fiche si elle manque : c'est la seule clé de la fiche que tu touches).
4. **Essai de bout en bout, sans fenêtre sur l'écran d'ETDEL** (tout en `--headless`) : monde recopié dans `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde\monde\le_havre` (`robocopy build\godot … /MIR`, après une passe à blanc `/L` qui ne doit lister aucun fichier à supprimer hors de ceux que la génération remplace), Pytheas 10 s sur la zone (comme à l'étape 6 : zone chargée, nombre de balises), puis les vérifications de Phileas que tu avais faites (`verifier_tuiles_monde`, `verifier_monde_reseau`). Dis si une aide hors de la grille gêne le moteur ou le poste ; **ne modifie ni Pytheas ni Phileas** : ce qui doit y changer se dit dans le compte rendu.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`, `PYTHONIOENCODING=utf-8`. Tu ne touches qu'à `outils/monde_3d/` et à `[vues_3d]` de `config/zones/le_havre.toml` : ni au maître, ni à `outils/monde_s57/`, ni à `docs/`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. Aucun téléchargement. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible.

## Compte rendu, 30 lignes au plus
Ce qui a changé (fichier, lignes) ; la sortie réelle des contrôles ; ce que tu vois sur les vues ; le résultat de l'essai Pytheas et Phileas ; ce qui doit changer ailleurs ; ce qui est douteux ou non vérifié. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_feux_hors_patch_3d.md`, terminé par ses références (documents utilisés, puis documents utiles).
