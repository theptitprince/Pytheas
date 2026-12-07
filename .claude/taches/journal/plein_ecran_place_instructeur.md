<!-- ETDEL © 2026 — rapport de l'étape 2 (poste instructeur) de la tâche « plein écran choisi par place » -->
# Plein écran choisi par place — étape 2, configurateur (agent instructeur)

Dépôt `D:\CLAUDE_CODE\_SIMU\Phileas`, `instructeur/configurateur/` seulement. Aucun commit. Ni `reseau/`, ni
`poste/`, ni Pytheas, ni `docs/` touchés. Contrat, point 2.

## Fichiers

- `instructeur/configurateur/configurateur.gd` :
  - `_plein_ecran: CheckBox` ; ligne « Fenêtre » avec la case « plein écran » (nœud `PleinEcran`), juste sous
    « Son », dans la grille de la place, pour toutes les places ;
  - infobulle : « Fenêtre de la place en plein écran, sinon en fenêtre ; sans effet sur un téléphone ou une tablette
    (toujours plein écran) ni avec des écrans joints (la fenêtre couvre ses écrans) » ;
  - `regler_place("plein_ecran", b)` avec la garde « valeur inchangée » (rend −1, rien n'est envoyé), comme
    `portrait` ; commentaire de `regler_place` complété ;
  - case inactive quand la disposition est figée (même liste que `_son`, `_sens`) ; état repris du message `cabines`
    dans `_rafraichir_place` (`set_pressed_no_signal`).
- `instructeur/configurateur/modele_cabine.gd` : `pour_envoi` envoie `plein_ecran` (booléen, défaut faux) ; en-tête
  (forme d'une place) et commentaire de `pour_envoi` complétés.

## Choix

1. **Libellé** : légende « Fenêtre » et case « plein écran », sur le modèle de la ligne voisine (légende « Son », case
   « sortie son de la cabine ») : la grille de la place met une légende à gauche de chaque contrôle. La ligne se lit
   « Fenêtre ☐ plein écran ». Si l'agent principal veut « Plein écran » en légende, c'est une ligne à changer.
2. **Place** : sous « Son » (et donc sous « Sens » et « Écrans joints ») ; les écrans joints, dont l'infobulle parle,
   sont deux lignes au-dessus.
3. La case reste active pour une place sans écran, une place Android ou à écrans joints (contrat : la case reste ;
   ces cas sont dits dans l'infobulle).

## Vérifications (sorties réelles)

1. `"$GODOT_PYTHEAS" --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` : code 0, aucune ligne « error ».
2. Lancement réel :
   - Serveur, depuis `Pytheas` : `.venv/Scripts/python.exe -m pytheas.serveur --preparation
     pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux
     --sans-nmea --cle-fichier <bloc-notes>\cle.txt`. `--preparation` et non `--scenario` : avec `--scenario`
     l'exercice est lancé et la disposition figée, la case serait inactive.
   - `PRET tcp=57225 udp=54745` ; arrêté par son PID seulement (`kill` du PID lancé) ; port libéré ensuite.
   - Poste instructeur réel (`instructeur.tscn`) mené par un script de conduite hors dépôt
     (`pilote_plein_ecran.gd` du bloc-notes), avec `--serveur 127.0.0.1 --port-tcp 57225 --cle-fichier … --sans-reglages`.
     Fenêtre posée à droite de tous les écrans, sans focus ; elle se ferme seule (15 s).

   Sortie du poste :
   ```
   INSTRUCTEUR 0.27.0 — serveur 127.0.0.1, port TCP 57225
   PHILEAS session établie avec 127.0.0.1:57225 : scénario essai_eflexer_petits_fonds, navire joué
   PILOTE cabine : Cabine 1 ; places avant l'essai : 0
   PILOTE envoi : plein_ecran = false
   INSTRUCTEUR configurateur : disposer (id 1) Cabine 1
   PILOTE place reçue : plein_ecran = false ; case cochée false, active true, visible true
   PILOTE infobulle : Fenêtre de la place en plein écran, sinon en fenêtre ; sans effet sur un téléphone ou une tablette (toujours plein écran) ni avec des écrans joints (la fenêtre couvre ses écrans)
   PILOTE capture configurateur_place_en_fenetre.png : 0 (1600 × 900), images dessinées 434
   INSTRUCTEUR configurateur : disposer (id 2) Cabine 1
   PILOTE après la case : place reçue plein_ecran = true ; case cochée true
   PILOTE même valeur renvoyée : regler_place = -1
   PILOTE capture configurateur_place_plein_ecran.png : 0 (1600 × 900), images dessinées 552
   INSTRUCTEUR configurateur : disposer (id 3) Cabine 1
   PILOTE après un autre geste (son) : place reçue plein_ecran = true, son = true ; case cochée true
   INSTRUCTEUR configurateur : disposer (id 4) Cabine 1
   PILOTE décochée : place reçue plein_ecran = false ; case cochée false
   INSTRUCTEUR configurateur : disposer (id 5) Cabine 1
   PILOTE places restantes : 0
   SCRIPT ERROR: 0
   ```
   Aller-retour complet par le serveur : défaut faux reçu, case cochée → `disposer` → `plein_ecran` vrai renvoyé ;
   même valeur renvoyée : rien n'est envoyé ; un autre geste (son) garde la case cochée ; décochée → faux renvoyé.
3. Captures dans `D:\CLAUDE_CODE\_SIMU\captures\plein_ecran\`, regardées :
   - `configurateur_place_en_fenetre.png` : place « conning complet », ligne « Fenêtre ☐ plein écran » sous « Son »,
     au-dessus de GPS et Gyro, alignée avec les autres lignes ;
   - `configurateur_place_plein_ecran.png` : même place, case cochée.
   Rien à corriger dans la mise en page. Remarque sans lien avec ce changement : sur la première capture, la case
   « sortie son de la cabine » (non cochée) est dessinée en surbrillance (survol supposé), comme avant.

## État laissé

`Pytheas\enregistrements\cabines\etat.json` copié avant l'essai ; l'essai finit par vider les places, comme au départ.
Fichier identique après l'essai (même somme MD5, 261dbf456953cbb32d1bf52c5f08069c) : rien à remettre.

## Reste à essayer par ETDEL

Au configurateur, en préparation, avec une vraie fenêtre de cabine (dépend de l'étape 2 de l'agent `interface`) :
cocher puis décocher « plein écran » d'une place de vue 3D et voir la fenêtre passer en plein écran puis en fenêtre ;
recharger une configuration enregistrée avant 0.31.0 (case décochée attendue).

## Références

### Documents utilisés
- `.claude/taches/plein_ecran_place.md` (contrat, point 2) ; `docs/50_postes.md` § 11.11.
- `Phileas/reseau/protocole.gd` (`_canonique_place`, `plein_ecran`) ; `Pytheas/pytheas/commun/protocole.py`
  (`_PLACE`) ; `Pytheas/pytheas/serveur/cabines.py`.
- `.claude/taches/journal/deux_gps_deux_gyros_instructeur.md` (méthode de l'essai réel du configurateur).

### Documents utiles
- `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` (0.31.0 : `configurateur`, `cabines`).
- `docs/90_organisation.md` § 14, § 15.
