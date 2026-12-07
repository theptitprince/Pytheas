<!-- ETDEL © 2026 — tâche : trafic, état « à quai », étapes de code -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Lis `CLAUDE.md`, `docs/00_cadre.md` (§ 4.4, § 4.5, § 4.8), `docs/90_organisation.md`, dans `docs/50_postes.md` le § 9 et l'« À faire » 0.31.0 (ligne « Trafic, état « à quai » »), puis **l'étude** `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_a_quai_etude.md` en entier : la solution, les fichiers et les lignes y sont (relevés dans `main` ; les copies de travail portent en plus des commits du jour : ne les défais pas).

## Décisions d'ETDEL (17/11/2026), acquises
- Un navire de trafic au statut « à quai », posé à moins d'**une largeur de navire** d'une face de quai, vient s'y coller ; au-delà, refus avec motif. **Bord** : celui que donne son cap au moment de la pose. **Collé** à la face.
- **Feux** : aucun feu de navigation, éclairage des ponts allumé la nuit (et par visibilité réduite, comme les autres feux du trafic). **AIS** : 5, amarré.
- **Mouvements illustratifs gardés à quai** (roulis, tangage, pilonnement comme aujourd'hui : sa décision, contre le défaut de l'étude) : la cinématique des mouvements ne change pas.
- **Appareillage** par une route à heure de départ : le contact avec son propre quai est ignoré jusqu'à son premier point de route ; l'abordage avec un autre navire reste actif ; le statut repasse à « route » dès que le navire prend de l'erre.
- **Basse mer** : rien de particulier, il s'échoue et se fige comme tout navire.
- Défauts de l'étude gardés : « à quai » refusé à un point de route et contre un quai qui porte des défenses (zone d'essai), jusqu'au jalon Amarrage ; quai plus court, coin ou coude : refus avec motif si le navire pénètre une autre face ou passe au-dessus de la terre ; déplacement en cours d'un navire à quai : recollé à moins d'une largeur d'une face, sinon refusé.

## Étapes (une par agent ; n'exécute que celle qu'on te donne)
Pytheas : copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur` (Python : `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\.venv\Scripts\python.exe`, par ce chemin complet, lancé par `-m` depuis la racine du chantier ; jamais `python` ni `py` nus). Phileas : `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur_phileas`. `tests\` de Pytheas n'est pas suivi par git : les tests sont déjà copiés dans le chantier, on les y modifie.
1. **Protocole, feux, contacts** (principal) : `pytheas/commun/protocole.py` (`a_quai` en dernier de `STATUTS_TRAFIC`, refusé à un point de route), `pytheas/commun/bibliotheque.py`, la table `feux_navire.STATUTS` (feu `ponts` seul, aucune marque, AIS 5), `pytheas/serveur/contacts.py` (un navire qui porte `discrets["quai"]` n'est pas figé par un ouvrage ; l'abordage n'est pas touché), `PROTOCOLE_RESEAU.md`, trois trames d'exemple (`pnj_ajouter_a_quai`, `etat_statut_a_quai`, `invalides/route_statut_a_quai`). La version du protocole reste 1. Essai court : tests du protocole, des feux et des contacts.
2. **Accostage et cinématique** (agent `scenarios`), après l'étape 1 : `pytheas/serveur/scenario/exercice.py` (fonction `accoster`, appelée pour un navire de trafic `a_quai` avant le contrôle de position ; refus « contact au départ » qui ignore le contact d'un navire à quai avec un ouvrage), `pytheas/serveur/trafic/cinematique.py` (statut « route » dès que u > 0 ; `quai` retiré au premier point de route passé ; **mouvements illustratifs inchangés**). Premier contrôle à faire : un flanc posé exactement sur la face n'est jugé ni « à terre » ni échoué. Essai court : tests du trafic et des scénarios ; un test neuf sur `port_2000` (collé, immobile, non figé dix minutes, appareillage à 60 s, sauvegarde et rejeu au bit près).
3. **Déplacement** (principal), après l'étape 2 : `pytheas/serveur/salle.py` (`deplacer` recolle un navire à quai ou refuse).
4. **Miroir du protocole** (agent `interface`), après l'étape 1 : `Phileas/reseau/protocole.gd` ; `outils/verifier_protocole.gd` contre les exemples du chantier de Pytheas : 0 faute.
5. **Poste instructeur** (agent `instructeur`), après l'étape 4 : libellé « À quai » dans la liste des statuts (`instructeur/pnj/route_pnj.gd`), pas d'« À quai » à un point de route (`editeur_route.gd`).

## Interdits
Pas de `git stash`. Aucune valeur inventée. Rien hors des fichiers de ton étape ; un besoin hors périmètre se signale. Les essais réels hors écran et la suite entière sont lancés par l'orchestrateur.

## Compte rendu
Court, un fichier par étape : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_a_quai_<n>.md` : fichiers et lignes, vérifications et résultat exact, défauts pris, ce qui reste douteux ; références à la fin.
