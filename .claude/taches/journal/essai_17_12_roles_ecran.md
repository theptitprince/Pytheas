<!-- ETDEL © 2026 — rapport : écran resté sans rôle au lancement, journaux du serveur et des postes (essai du 17/12/2026) -->
# Écran resté sans rôle au lancement ; journaux

Chantier `roles_ecran`, branche `chantier/roles_ecran` (depuis `main` 7c7582b). Tâche : `.claude/taches/essai_17_12_roles_ecran.md`.

## État pour une reprise
- Les quatre points sont faits et commités sur `chantier/roles_ecran` : le diagnostic, le remède, le journal du serveur gardé dès le démarrage, et un journal par application et par processus de Phileas. Ni push ni fusion.
- Les essais purs et les contrôles Godot headless passent. Le contrôle réel est rejoué avant et après le remède, captures à l'appui.
- Les essais réseau ciblés sont joués sur signal de l'orchestrateur et passent (§ 5) ; la suite complète n'est pas jouée.
- Reste pour la fusion :
  - poser les trois lignes de `lancer()` dans `instructeur.gd` (§ 4) ;
  - ajouter `a_relancer` à la ligne 0.31.0 du tableau des versions de `PROTOCOLE_RESEAU.md` (§ 4) ;
  - écrire la ligne du journal de Phileas dans `docs/50_postes.md` (§ 4) ;
  - après la reconstruction du dossier d'essai, vérifier que chaque exécutable (Vue, Instruments, Radar, ECDIS, Instructeur) démarre et écrit son `<application>_*.log`. Le nouvel autoload `socle/journal.gd` est la seule panne qui les arrêterait tous.

## 1. Diagnostic, prouvé par les journaux de l'essai
Journaux lus, sans rien toucher : `_SIMU_ESSAI\Pytheas\enregistrements\sessions\2026-12-17_185805_preparation\serveur.log` et `%APPDATA%\Godot\app_userdata\Phileas\logs\godot2026-12-17T18.59.28.log`, `…T18.59.30.log`, `…T19.09.46.log`.
- **18:58:06** : exercice lancé ; déclenché à 18:58:24.
- **Avant 18:58:06** : un seul processus Phileas Instruments tourne sur l'écran 2. Son journal Godot (`…T18.59.28.log`, entremêlé de lignes du radar qui écrivait le même `godot.log` : point 4) dit, dans l'ordre :
  - `PHILEAS 0.29.0 — Phileas Instruments, fenêtre conning`, puis `écran 2 : configuration (Cabine 1, conning complet)` ;
  - `état publié : exercice 32, pas 0, en pause`, puis `pas 1, en marche` : il était donc là au lancement et au déclenchement, resté à son écran de configuration.
  - Côté serveur, c'est la session 3, ouverte avant le lancement : aucun `serveur.log` ne la nomme (point 3).
- **18:59:07** : la session 3 se ferme (« au revoir du client »).
- **18:59:09** : le même processus rouvre une session (second `session établie` de son journal), la session 4, « fenêtre conning », écran 2 « (instruments, libre) ».
  - Elle conduit `ferry_215_1` avec son propre rôle `conning` et allume le sondeur à 18:59:13 : elle fonctionnait.
  - Ce retour est vraisemblablement passé par « Changer de rôle » et l'accueil, mais ce n'est pas établi.
  - Fermée à 18:59:25.
- **18:59:30** : Phileas Vue lancé, relancé en Forward+. Session 5 à 18:59:36, écran 2 « (vue, libre) ». Elle prend `vue_conning` à 18:59:52 et tout marche ; le pilote est manœuvré par cette session.
- **Conclusion** : la place attendait Phileas Vue, et c'est Phileas Instruments qui était sur son écran au lancement (session 3). Il est resté au grand numéro jusqu'à ce qu'ETDEL change de rôle, puis le ferme et lance Phileas Vue.
- **Le message existait** : « Rôle « … » : lancer Phileas Vue sur cet écran ». Il s'écrivait en 4ᵉ ligne, du même gris atténué que les autres, sous le grand numéro (capture ci-dessous). D'où « je n'ai vu aucun message ».
- **Autre trouvaille** : le serveur comptait cette fenêtre comme écran de conduite présent (`conduite` vrai). La salle l'annonçait aussi `vue_conning` conduisant le navire, si bien qu'aucun avertissement ne partait au poste instructeur.

## 2. Reproduction, en vrai, avant le remède
- **Code d'avant le remède** : `git archive 7c7582b` dans le scratchpad (Phileas importé à froid, Pytheas).
- **Serveur** : `python -m pytheas.serveur --preparation pytheas/banc_essais/scenarios/essai_ferry_215_petits_fonds.toml --zone essai --port-tcp 47430 --port-udp 47431 --sans-journaux`.
- **Fenêtre** : Phileas `--application instruments --accueil --serveur 127.0.0.1 --port-tcp 47430 --fenetre --capture … --capture-apres 40`. C'est une fenêtre libre sans navire, comme celle d'ETDEL.
- **Instructeur scripté**, hors dépôt (scratchpad `piloter.py`, sur `tests/serveur/conftest.Client`) :
  - disposition de « Cabine 1 » avec une place « conning complet » de rôle `vue_conning`, qui reçoit cet écran ;
  - « lancer », puis « déclencher ».
- **Résultat** : le défaut se reproduit. Au journal : `PHILEAS écran 1 : configuration (Cabine 1, conning complet)`. Côté serveur, la salle donne la fenêtre `["vue_conning", "propre"]`.
- **Capture** : `captures\essai_17_12\avant_remede_instruments_sur_vue_conning.png`. On y voit le grand numéro et quatre lignes grises, le message en dernière.
- **Fenêtre à l'écran** : la fenêtre de cette capture a paru à l'écran environ 40 s, vers 19 h 58. Elle était en `--fenetre`, avant la consigne qui demande des contrôles hors écran.
- **Premier essai écarté** : il était lancé sans `--accueil`. La fenêtre conduisait alors le navire joué du scénario avec son propre rôle : ce n'est pas le cas d'ETDEL, et la capture est supprimée.
- **Non rejoué** : l'ordre des faits du 17/12 tel que la tâche le décrit (cabine supprimée puis rechargée pendant que les fenêtres sont connectées, Phileas Vue déjà placée sous un serveur précédent). Les journaux ci-dessus suffisent à établir la cause : c'est Instruments, sur une place de Vue.

## 3. Remède (commit 2b07259)
**Serveur**
- `cabines.py` (`etat`) : chaque cabine porte `a_relancer`, une liste de `{place, application, attendue}`.
  - Une place y entre si son écran est présent, ses rôles non vides, et si son application annoncée est non vide et différente de `application_des_roles(roles)`. Une application vide est celle du projet ouvert dans l'éditeur, qui admet tout.
  - Une telle place ne compte plus pour `conduite`.
- `reseau.py` (`message_cabines`) : une session placée (non libre) dont l'application ne montre pas sa fenêtre n'entre plus dans `conduites`. Sans cela, le cas d'ETDEL gardait `conduite` vrai après le lancement.
- `protocole.py` (`_CABINE_ETAT` seulement) : ajout compatible, défaut `[]`. Sont aussi mis à jour `PROTOCOLE_RESEAU.md` (message cabines ; le sens de `conduite`, qui était inversé dans la doc, est corrigé) et `exemples_protocole/cabines.json`.

**Phileas**
- `reseau/protocole.gd` (cabines seulement) : `a_relancer` lu.
- **Fenêtre** (`poste.gd`, `motif_relance` ; `ecran_configuration.gd`, `_dessiner_alerte`) :
  - Un bandeau rouge plein, au milieu de l'écran, nomme l'application lancée et celle que la place attend : « Phileas Instruments lancé ici — la place « conning complet » (vue 3D et bande d'instruments) attend Phileas Vue : fermer et lancer Phileas Vue sur cet écran ».
  - Le grand numéro est réduit et remonté.
  - Le bandeau paraît dès que la place est affectée, en configuration comme en simulation.
  - Ligne au journal : `PHILEAS écran N : configuration, Phileas Instruments lancé, Phileas Vue attendu (Cabine 1, conning complet)`.
- **Configurateur** (`modele_cabine.gd`, `configurateur.gd`) :
  - L'avertissement de la cabine dit « <place> : Phileas Instruments lancé, Phileas Vue attendu ». Il est rouge si la cabine n'a plus d'écran de conduite. Il s'affiche, par le signal existant `avertissements_changes`, à droite des onglets et dans l'infobulle du bouton « Lancer l'exercice ».
  - La ligne de l'écran porte « · à relancer » ; elle est atténuée comme un écran absent, avec les deux noms dans l'infobulle et dans le champ « Écran ».
  - Les rôles et les onglets que l'application de l'écran présent ne montre pas sont grisés. Rien n'est grisé sur une place sans écran, avec un écran absent ou d'application vide.
  - Le rôle d'une place ne change jamais tout seul : `Modele.attribuer` est inchangé.
- **Rien n'est bloqué** : le lancement reste possible.

**Journal du serveur dès le démarrage** (`__main__.py`, `_LignesAnterieures` ; `journaux.py`, `lignes_anterieures`)
- Les lignes d'avant la première session de journaux sont gardées horodatées, 2000 au plus (`# ESTIME` justifié).
- Elles sont versées d'un bloc en tête du `serveur.log` de la première session, une seule fois. Une ligne signale les pertes s'il y en a.

**Un journal par application et par processus de Phileas**
- Le `godot.log` du moteur reste en service (réglage par défaut) en plus de ce journal : il garde la trace d'un échec de démarrage d'avant l'autoload (pilote graphique, pck, script préchargé), pour un exécutable sans console. Il est commun aux applications et s'entremêle ; le journal par application est la référence pour dater un incident.
- L'autoload `socle/journal.gd` ajoute un `Logger` (`OS.add_logger`) qui écrit `user://logs/<application>_<AAAA-MM-JJ_hh-mm-ss>_<pid>.log`. L'application vaut vue, instruments, radar, ecdis, instructeur ou phileas.
- 10 fichiers sont gardés par application (`# ESTIME`). Le dossier des réglages ne change pas.

- Relecture du 17/12 : une fenêtre libre n'est plus signalée (seuls les écrans pilotés) ; essai `test_fenetre_libre_pas_a_relancer`.
- Rôles regroupés : aucun regroupement ne contient de rôle du monde (`motif_fenetre` n'admet que `FENETRES_ONGLETS`, sans `vue3d` ni `vue_conning`), donc `application_des_roles` (Python, « un rôle du monde ») et `Applications.role_admis` (Godot, « tous ») concordent sur toute place admise ; rien à accorder.
- Rejoué après la relecture (17/12, 21 h 40) : essais purs 482 passés ; `test_ecrans_cales.py` avec ports 10 passés ; `verifier_configurateur_roles` 53, `verifier_journal` 6, `verifier_protocole` 0 faute, conformes. `test_reconnexion.py` est adapté (sa fenêtre radar libre n'est plus signalée) mais **pas rejoué** : il ouvre des ports, à jouer avant la fusion.

## 4. Hors de ce chantier, à poser à la fusion
- **`Phileas/instructeur/instructeur.gd`**, réservé à l'autre chantier : une vraie notification au clic sur « Lancer l'exercice ».
  - Où : dans `func lancer() -> int`, juste après `_id_lancer = _commander(Protocole.ACTION_LANCER)` (l. 1741 de `main` 7c7582b).
  - Quoi :
    ```gdscript
    	if not avertissements_cabines.is_empty():      # 17/12/2026 : écran absent ou à relancer, signalé sans bloquer
    		notifier("Lancé avec : " + " ; ".join(PackedStringArray(avertissements_cabines.map(
    				func(a: Dictionary) -> String: return str(a["texte"])))))
    ```
- **`Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md`** : la ligne 0.31.0 du tableau des versions reçoit « `cabines.cabines[].a_relancer` (ajout compatible) ». Elle n'est pas touchée ici, pour ne pas entrer en conflit avec le chantier `scenarios`.
- **`docs/50_postes.md`**, ligne proposée : « Journal de fichier de Phileas : un fichier par processus, `user://logs/<application>_<date>_<heure>_<pid>.log` (vue, instruments, radar, ecdis, instructeur, phileas), 10 gardés par application ; le `godot.log` du moteur reste en service en plus, pour les échecs de démarrage ; le journal par application est la référence pour dater un incident. »
- **Commentaires devenus inexacts**, qui nomment encore `user://logs/godot.log` : `Pytheas/pytheas/lanceur/__init__.py` l. 79-80, `Pytheas/installation/construire.ps1` l. 60, `export_presets.modele.cfg` l. 50. Le comportement ne change pas, car le lanceur relaie les sorties standard.

## 5. Ce qui est prouvé, rapporté, non vérifié
**Prouvé ici**
- **Contrôle réel après le remède**, hors écran : fenêtre placée par `--position 20000,20000`, capture par `--capture`, serveur et instructeur scripté comme au § 2, sur le code du chantier.
  - La fenêtre montre le bandeau : `captures\essai_17_12\apres_remede_instruments_sur_vue_conning.png`.
  - Le serveur publie `a_relancer: [{"place": "conning complet", "application": "instruments", "attendue": "vue"}]` et `conduite: false`, exercice lancé et déclenché.
- **Journal du serveur**, contrôle réel avec `--enregistrements` au scratchpad : le `serveur.log` de la première session commence par l'annonce, « PRET », l'ouverture des sessions, l'écran annoncé « (instruments, libre) », la disposition et « lancement… ». Ce sont exactement les lignes qui manquaient le 17/12.
- **Journal de Phileas**, contrôles réels : `instruments_…_<pid>.log` en fenêtre, `radar_…` et `ecdis_…` en headless. Chacun reçoit ses lignes PHILEAS, y compris quand le processus est tué ; le vidage se fait à chaque ligne.
  - Pendant que le processus tourne, l'Explorateur de Windows montre une taille de 0 octet ; le contenu est pourtant bien écrit.
  - Des `godot*.log` du moteur paraissent dans le même dossier, comme prévu (voir § 3) ; ceux que j'ai lus viennent des autres chantiers (explorateur de scénarios, `verifier_lissage_ecdis`, ECDIS sur le port 47440). Aucun ne nomme le port 47430 ni ce chantier.
- **Message `cabines` après « lancer »**, contrôle réel sur 47430 : deux messages arrivent entre l'accusé de « lancer » et celui de « déclencher », et le dernier porte `a_relancer`. L'essai réseau qui l'attend ne restera donc pas bloqué.
- **Contrôles Godot headless** :
  - `verifier_configurateur_roles.gd` : 53 contrôles, conforme ;
  - `verifier_journal.gd` : 6 contrôles, conforme ;
  - `verifier_protocole.gd` sur `exemples_protocole` : 213 trames valides, 251 refusées, 0 faute, conforme.
- **pytest purs** (`test_journaux_monde.py`, `noyau/test_protocole.py`, `noyau/test_serveur_sans_ecran.py`, les deux nouveaux essais purs de `test_ecrans_cales.py`) : 479 passés.
- **pytest réseau ciblés**, sur signal de l'orchestrateur : `tests/serveur/test_ecrans_cales.py` (dont le nouvel `test_instruments_sur_vue_conning_signale_et_sans_conduite_au_lancement`), `test_reconnexion.py` (vérification `a_relancer` ajoutée), `test_instructeur_cabines.py`, `test_cabines_preparation.py` : 43 passés en 92 s.
- **`verifier_reconnexion.gd`** (faux serveur, port ouvert ; non modifié) : conforme, sortie 0.

**Rapporté par les sous-agents, non rejoué par moi**
- `verifier_cabines_instructeur.gd` : conforme.
- Les deux captures rendues par script : `alerte_ecran_configuration.png` et `alerte_ecran_configuration_portrait.png`. Leurs fenêtres ont paru un instant, avant la consigne.
- L'import à froid de Phileas.

**Non vérifié**
- **Poste instructeur réel** : pas lancé. L'avertissement et les rôles grisés sont prouvés par `verifier_configurateur_roles.gd` sur un vrai `Configurateur`, pas à l'écran.
- **Exports** (exe) : non construits. Le risque à connaître : `socle/journal.gd` est un autoload, et un export qui l'exclurait ne démarrerait pas. Les filtres d'export n'excluent pas `socle/`.
- **Ordre des faits du 17/12** avec la cabine supprimée puis rechargée : non rejoué (§ 2).

## 6. Questions ouvertes (défaut entre parenthèses)
- Le rôle est nommé différemment sur la fenêtre (« vue 3D et bande d'instruments ») et au configurateur (« Vue et conning ») : faut-il un seul libellé ? (Défaut : laisser ainsi.)
- La salle publie encore la fenêtre restée en configuration comme `vue_conning` conduisant le navire (`fenetres` du message salle) : ce n'était pas dans la tâche. (Défaut : laisser ; l'état des cabines dit la vérité.)

## Références
**Documents utilisés** : `.claude/taches/essai_17_12_roles_ecran.md` ; `CLAUDE.md` ; `docs/50_postes.md` § 10.2, § 11, § 13 ; `.claude/taches/journal/essai_14_12_reconnexion.md` ; `.claude/taches/journal/essai_exe_manche.md` (contrôles hors écran) ; journaux de l'essai du 17/12 (`_SIMU_ESSAI\Pytheas\enregistrements\sessions\2026-12-17_185805_preparation\serveur.log`, `%APPDATA%\Godot\app_userdata\Phileas\logs\godot2026-12-17T18.*.log`) ; `Pytheas/pytheas/serveur/cabines.py`, `reseau.py`, `__main__.py`, `journaux.py` ; `Phileas/poste/poste.gd`, `ecran_configuration.gd`, `applications.gd` ; `Phileas/instructeur/configurateur/configurateur.gd`, `modele_cabine.gd` ; `Pytheas/tests/serveur/conftest.py`.
**Documents utiles** : `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` (message cabines) ; `docs/90_organisation.md` § 14 ; `Pytheas/CHANGELOG.md`, section « En cours » ; documentation Godot 4.7, classe `Logger` et `OS.add_logger`.
