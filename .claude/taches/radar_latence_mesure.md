ETDEL © 2026 — tâche : radar, mesurer les décrochages avant toute correction (étape 1, 25/11/2026)

Tu tournes sans personne pour te répondre : en cas de doute, applique le défaut écrit ici et note-le au rapport.

**Règle (ponytail ultra, ETDEL)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui ne soit demandé ; le compte rendu finit par ce qui n'a pas été fait ou vérifié.

## But
ETDEL : « Il semblait fonctionner très bien avant, au début. » Le radar du 15/11/2026 (Pytheas ebd9f9d, Phileas 24b2da3) est la référence de fluidité. Depuis : monde `manche` (grille grossière de 36 à 40,8 m) et neuf commits du radar, de 9aa71a8 à bea7d65 (`git log ebd9f9d..20418bf -- pytheas/serveur/capteurs/radar`). Les décrochages relevés (lots en retard, lots sautés) viennent de mesures de sessions faites en partie sur un PC chargé. ETDEL n'a pas encore essayé le radar sur `manche`. **Établir s'ils existent sur un PC calme, et à quelle charge ils apparaissent.** Aucune correction dans cette tâche, aucun commit.

## Copies (rien d'autre ne s'écrit)
- Code mesuré à 20418bf : `D:\CLAUDE_CODE\_SIMU\chantiers\radar_latence` (branche `chantier/radar_latence`), **en lecture** dans cette tâche.
- Référence ebd9f9d : `git worktree add --detach <scratchpad>\ref_ebd9f9d ebd9f9d` depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` ; Phileas 24b2da3 de même s'il le faut (`<scratchpad>\ref_phileas_24b2da3`). Retire-les à la fin par `git worktree remove`.
- Harnais, scénarios, journaux et sorties : dans ton scratchpad seulement.
- Monde : `Pytheas\monde\le_havre`, `port_2000` et `manche` en **lecture seule**. Note l'édition du paquet `manche` (empreinte) à chaque série.
- **Interdits** : écrire dans `Pytheas\`, `Phileas\`, `_SIMU_ESSAI` ou un autre chantier (dont `chantiers\pyramide` et `chantiers\trafic_fluide_phileas`) ; `git clean`, `git stash`, tout nettoyage dans un chantier (ses jonctions mènent aux données communes) ; arrêter un processus qui n'est pas à toi (relève tes PID).
- Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` sur la copie mesurée ; le `.venv` est installé en `-e` sur `Pytheas\` : **chaque passage écrit `pytheas.__file__` et le HEAD de la copie, pour le serveur et pour le processus radar** (spawn). Un passage sans cette preuve ne compte pas.
- Serveur : `--enregistrements` vers ton scratchpad, jamais `derniere` pour un rejeu. Ports TCP 47330, UDP 47331, vidéo 47332 et 47333 (vérifie qu'ils sont libres).
- Fenêtres Phileas : hors écran (`--position -6000,-6000` comme les rapports précédents), fermées par `--quitter-apres`. Godot : la commande `godot` (4.7.2) sur la copie Phileas voulue ; pas d'exe.

## Trois cas, mêmes conditions
| Cas | Code | Zone |
|---|---|---|
| A, référence | ebd9f9d (Phileas 24b2da3) | `le_havre` |
| B | 20418bf (Phileas `main`) | `le_havre` |
| C | 20418bf (Phileas `main`) | `manche` |

B sépare « code » de « monde » : si B égale A, la cause est dans la voie `manche` (fenêtres, marée du monde). Vérifie d'abord que ebd9f9d charge le paquet `le_havre` d'aujourd'hui ; sinon, dis-le et propose l'équivalent.

Scénario commun (hors git, scratchpad) : E-Flexer à 12 nœuds dans le chenal d'accès du Havre, même position WGS84, même cap, même marée (fixe si les deux codes la prennent, sinon note l'écart), deux ou trois cibles de trafic. Échelles 0,75, 1,5, 3, 6 et 12 M ; un radar, puis deux (TX A et TX B, deux fenêtres Phileas Radar).

## Ce qui se mesure, du serveur à l'écran
Par passage, en séparant **départ** (jusqu'à la mise en service des fenêtres), **régime** et **changement de fenêtre** : médiane, 99 %, max et nombre de :
- durée des lots radar en **temps réel et en temps processeur** (ce qui sépare « calcule plus » de « attend » : verrou de Python, disque, machine) ; lots en retard, lots sautés ;
- retard du thread physique (pas moyen, retard max) ;
- côté Phileas Radar : rayons reçus contre envoyés, datagrammes écartés, cadence des balayages reçus, et retard de l'image sur le navire (numéro de pas du rayon reçu contre pas courant reçu par TCP, si le format le permet) ; cadence de rendu de la fenêtre (images par seconde).
- Charge du PC (processeur total, cœurs, mémoire libre) au début et à la fin de chaque passage.

Réemploie d'abord ce qui existe : bilans du processus radar (`boucle_radar`), bilan du serveur, journaux de Phileas Radar. Ce qui manque côté Phileas se mesure **sans modifier Phileas** (script Godot ou écouteur UDP externe hors git) ; si c'est impossible, dis ce qu'il faudrait instrumenter, sans le faire.
Vérifie qu'une fenêtre à `-6000,-6000` rend à la même cadence qu'une fenêtre visible (Windows peut ralentir une fenêtre hors écran) ; si ce n'est pas établi, dis-le : un passage visible se fera sur l'accord d'ETDEL.

## Charge synthétique
Un réglage du harnais : 0, 25, 50, 75 % des 28 cœurs logiques occupés par des processus de calcul à toi (priorité normale), arrêtés à la fin du passage.

## Ce que tu fais, ce que fait l'orchestrateur
1. **Inventaire** : ce que les bilans existants donnent déjà, ce qui manque (court).
2. **Harnais** hors git, un seul script de lancement par cas, sortie chiffrée lisible (CSV ou JSON + tableau), avec la preuve du code exécuté.
3. **Passage court** de chaque cas (60 s, 1,5 et 6 M, un radar, charge 0) pour prouver que le harnais marche. PC non garanti calme : ces chiffres ne valent pas mesure, dis-le.
4. Écris dans le rapport **les commandes exactes des séries longues** (par cas, échelle, nombre de radars, palier de charge ; 180 s par passage, deux passages chacun) et leur durée totale. **L'orchestrateur les lance lui-même**, pendant une plage de calme.
Pas de bissection ni de profil dans cette tâche : ils viendront avec les chiffres.

## Rapport
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_latence_mesure.md`, 40 lignes au plus : inventaire, harnais (chemins), chiffres du passage court par cas, commandes des séries, ce qui n'a pas pu être mesuré, non vérifié ; références en fin.

## Références
Utilisés : `CLAUDE.md` (règles 2, 7, 8) ; `docs/00_cadre.md` § 4.8 ; `docs/20_instruments.md` § 6.3 ; journaux `radar_a_la_demande.md`, `radar_fenetre_fine.md`. Utiles : `radar_pas_grille_etude.md`, `pytheas_maree_radar_cache.md` ; `installation/NOTICE_RADAR.md`.
