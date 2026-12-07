<!-- ETDEL © 2026 — tâche : fond lu au pied des faces de quai (B, décidé par ETDEL le 27/11/2026) -->
Tu tournes sans personne pour te répondre. Écriture permise : copie Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\quai_fond` (branche `chantier/quai_fond`, partie de `main` a71dbb1), fichier `pytheas/serveur/environnement/champs.py` (délégation confirmée par l'orchestrateur général) et `tests\` de la copie (non suivi) ; ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\quai_fond_face.md`. Pas de commit. Jamais `python` ni `py` nus : `.venv\Scripts\python.exe -m …` depuis la racine de la copie (vérifie `pytheas.__file__`). Compte rendu court.

## Cadre
Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` (règles 1, 5, 7), `docs\00_cadre.md` (§ 4.5, § 4.8), `docs\10_physique.md` § 5.8 (fond vertical au pied des ouvrages), `docs\50_postes.md` § 9.3 (« à quai »), et l'étude `journal\quai_appareillage_etude.md` (cause, prototype, chiffres, tests de reproduction dans `C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad\test_quai_appareillage.py`).

## Décision (B, ETDEL, 27/11/2026)
Dans `EnvironnementZone._calculer` : un point de sonde de la carène **lu à terre** à moins d'**un pas de la grille** (lu de la grille du monde, jamais un littéral : pas du niveau le plus fin présent au point, celui que `cotes` interpole, ou `pas` d'une `BathymetrieGrille` ; 5 m au pied des quais de `manche`) d'une **face de quai** (`_quais_monde` de `commun/zone.py`, et elles seules : pas les faces OUVRAGE des portes d'écluse de `chantier/portes` 065b23f, ni les autres ouvrages) prend la hauteur d'eau lue à un pas devant la face, du côté de l'eau. Le fond n'est jamais rendu moins profond ; « à terre » ne change nulle part ailleurs ; aucun cas particulier selon le navire (trafic et navire joué, même règle). Fonction pure, rien dans `self` d'évolutif.

## À couvrir (non vu par le prototype)
1. Angle rentrant de darse : le point « un pas devant » une face peut tomber derrière l'autre face ; il doit lire de l'eau ou la règle ne s'applique pas.
2. Bouts de face (au-delà de l'extrémité du segment) : pas de projection hors du segment.
3. Ce qui retient un trafic à quai avant son premier point (aucune règle de fond dans la bande) : le dire, et ne rien ajouter sans accord.

## Contrôles
- Tests (dans `tests/scenarios/test_trafic_a_quai.py` et un fichier de test de l'environnement) : appareillage parallèle à 3 nd non figé sur 115 m (Port 2000, Le Havre, `manche`) ; glissé au repos sur les dents de l'étude (27,5 m ; 6,5 m), avec et sans `quai` : pas d'échouage ; témoin à 6 m derrière la face : « echouage » ; angle de darse et bout de face.
- Navire joué, simulation RK4 réelle : appareillage collé au quai sur `port_2000`, `le_havre`, `manche`, à marée montante et descendante : ni figé ni échoué à tort.
- Non-régression : empreintes du banc (`EMPREINTE_TRANSIT` et autres) et rejeu au bit près inchangés là où rien n'était figé ; `pytest -m "not lent"` de la copie.

## Rapport
Fichiers et lignes, tests et emplacement, chiffres avant/après, non vérifié ; mise à jour à faire du § 5.8 (texte proposé, pour l'agent principal) ; puis Références.

## Ajout (orchestrateur général, 27/11/2026)
ETDEL a retenu B **et** C : le projet Monde corrigera aussi la grille elle-même (C : fond en eau au pied des faces, dans une chaîne à venir). B doit rester juste quand C sera livré : aucune double correction (quand la maille au pied de la face est déjà en eau, B ne change rien). Un test le prouve sur une grille où la maille au pied de la face est déjà en eau (grille fabriquée pour le test ou zone modifiée dans le test, jamais un fichier de zone retouché).
Preuves attendues en plus : appareillage de Port 2000 et du Havre sans figeage, navire joué (RK4) **et** trafic ; rejeu au bit près ; `pytest -m "not lent"`. Les zones (`monde\port_2000`, `le_havre`, `manche`) et `tests\` sont copiés dans la copie, non suivis : ne les commite pas, ne les modifie pas. Pas de Godot nécessaire ; si tu lances un serveur, ports 47980/47981, `--enregistrements` au scratchpad, arrêt par PID noté.
