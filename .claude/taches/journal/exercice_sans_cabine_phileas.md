<!-- ETDEL © 2026 — compte rendu : exercice sans cabine, étape 1 (poste instructeur) -->
# Exercice sans cabine, étape 1 : poste instructeur (17/11/2026)

Copie `chantiers\instructeur_phileas`, rien committé. Un seul fichier de jeu touché : `instructeur/instructeur.gd`.

## Changements
- `noms_cabines` (l. 1243) : tri naturel (`naturalnocasecmp_to`), « Cabine 2 » avant « Cabine 10 ».
- `cabine_libre` (l. 1247-1259) : plus de `""` ; sinon « Cabine k », k premier entier ≥ 1 absent de `noms_cabines()` (qui contient déjà les cabines des navires de la préparation).
- `ajouter_navire` (l. 1276-1285) : `d_office` (cabine rendue absente de `noms_cabines()`) ; notification « « <nom> » en attente de cabine (<Cabine k>) » à la place de « ajouté au trafic ».
- `_changer_navire` (l. ~1405) : l'autre navire prend l'ancienne cabine du navire choisi (échange) au lieu de `""`.
- Essai court : `outils/verifier_cabines_instructeur.gd` (sous-classe de `PosteInstructeur` sans interface ni serveur).

## Appelants vérifiés
- `cabine_libre` : un seul appelant, `ajouter_navire`. Rien ne comptait sur `""` (le test `cabine.is_empty()` de la notification est remplacé ; le champ `cabine` vide reste le trafic ajouté par `pnj/panneau_pnj.gd`, non touché).
- `noms_cabines` : `cabine_libre` et `_remplir_cabines` (liste déroulante, l'ordre naturel y convient) ; `panneau_pnj.gd` a sa propre `_noms_cabines`, non touchée.
- `_changer_navire` : seulement les signaux des contrôles cap, vitesse et cabine (l. 669-679).

## Vérifications
- `godot --headless --path chantiers\instructeur_phileas --import` : cache absent au départ, import terminé sans erreur.
- Essai court `--script res://outils/verifier_cabines_instructeur.gd` : 8 « ok », aucun échec, code 0 : trois navires sur préparation vide, cabines 1, 2, 3 distinctes ; notifications d'office ; échange (3,2,1) ; tri naturel ; cabine du configurateur (4) prise avant l'office ; « Cabine 10 » puis « Cabine 5 » d'office sans collision. Godot signale des fuites de RID à la sortie (objets de l'essai non libérés), sans effet.

## Défauts pris
- Notification d'office seulement pour une cabine absente de `noms_cabines()` avant l'ajout (une cabine du configurateur libre n'est pas « d'office »).
- Aucune notification au clic sur Lancer (hors tâche).

## Doutes / non vérifié
- Poste réel non lancé : ni l'affichage de la liste déroulante, ni la notification à l'écran, ni l'avertissement rouge (dépend de l'étape 2, `reseau.py`).
- Échange : si le navire choisi vient d'une cabine, l'autre prend cette cabine ; si l'autre porte une `route` ou un `statut`, rien à nettoyer (un joué n'en a pas).

## Essai réel hors écran (poste instructeur de la copie `instructeur_phileas` + serveur de la copie `instructeur`)
Sans bouchon : `ajouter_navire`, `_changer_navire`, `_enregistrer_scenario`, `_charger_scenario`, `retirer_navire`, `lancer` du vrai poste.
- Serveur (PID 24424, arrêté par `taskkill /T`, enfants 4516 et 25852 ; absents ensuite, plus aucun port 47920 en écoute) : `.venv\Scripts\python.exe -m pytheas.serveur --preparation --zone essai --port-tcp 47920 --port-udp 47921 --enregistrements <tmp>\enreg --cle-fichier <tmp>\cle.txt --sans-journaux --sans-nmea --duree 900`, depuis `chantiers\instructeur` (`pytheas` lu dans cette copie), `APPDATA` et `LOCALAPPDATA` redirigés. Deux serveurs précédents (19228, 9248) abandonnés puis arrêtés pour repartir d'une préparation vide.
- Poste : `Godot_v4.7.2-stable_win64_console.exe --path chantiers\instructeur_phileas --position -6000,-6000 --audio-driver Dummy --script <tmp>\pilote_a.gd (puis pilote_b.gd) -- --serveur 127.0.0.1 --port-tcp 47920 --port-udp 47921 --cle-fichier <tmp>\cle.txt --poste PC_essai --quitter-apres 120 --fenetre` ; les deux postes se sont fermés seuls (pilotes : `quit()`), code 0. `<tmp>` = scratchpad `sans_cabine` (pilotes, journaux). Piège : `godot.cmd` lit `%LOCALAPPDATA%`, redirigé : appeler l'exe directement.
- Navires séparés de 600 m (n +0, +600, −600) par le pilote : trois navires ajoutés au même centre se superposent, et le serveur marque les suivants invalides (contact), donc absents de `cabines` et du scénario enregistré. Un premier essai avec +1200 m a échoué : « échoué au départ », 2,4 m d'eau sur la zone `essai`.

Résultats (lus dans la sortie du pilote, `captures\sans_cabine\`) :
1. `1a_ajout_1.png`, `1b_ajout_2.png`, `1c_ajout_3.png` : page Exercice après chaque ajout ; 1c : trois navires, champ Cabine = Cabine 3, notification orange « « conteneurs_blandine_delmas_3 » en attente de cabine (Cabine 3) » sur la carte. Poste et serveur : (_1, Cabine 1), (_2, Cabine 2), (_3, Cabine 3), motifs vides, aucun au trafic. La liste des navires est tronquée à droite (cabine non lisible dans la liste, seulement dans le champ Cabine).
2. `2_onglet_cabines_apres_ajouts.png` : onglet Cabines sans avoir touché au configurateur : `etat.cabines` = Cabine 1, 2, 3 (conduite faux) ; trois avertissements rouges « Cabine k : aucun écran de conduite présent » à droite des onglets et dans l'infobulle de Lancer. **Oui : elles paraissent dès l'ajout** (déjà lisibles sur 1c, avant d'ouvrir l'onglet). Le sélecteur de l'onglet montre « Cabine 1 — conteneurs_blandine_delmas_1 », sans écran.
3. `3_echange_troisieme_cabine_1.png` : le troisième navire prend Cabine 1 ; poste et serveur : _1 → Cabine 3, _2 → Cabine 2, _3 → Cabine 1 ; aucun au trafic ; cabines et avertissements toujours 1, 2, 3 ; liste « Cabines et fenêtres connectées » : Cabine 3 — _1, Cabine 2 — _2…
4. Scénario `essai_sans_cabine` enregistré dans `<tmp>\enreg\scenarios`, les trois navires retirés (préparation vide, cabines et avertissements disparus), puis rechargé : `4_scenario_recharge.png`, les trois navires reviennent avec leurs cabines (3, 2, 1). Lignes du fichier : `joue = true` / `cabine = "Cabine 3"` (_1), `joue = true` / `cabine = "Cabine 2"` (_2), `joue = true` / `cabine = "Cabine 1"` (_3).
5. Poste fermé, nouveau poste (session 2, même clé, même serveur) : `5a_reouverture_exercice.png`, `5b_reouverture_cabines.png` : cabines 1, 2, 3 et les trois avertissements rouges présents dès l'ouverture (lus à 8 s, sans rien toucher). La clé ne gêne pas la réouverture.
6. Lancer : `6_apres_lancer.png`, bandeau « LANCÉ, EN ATTENTE — essai_sans_cabine » avec « Déclencher » ; serveur : « exercice lancé : « essai_sans_cabine », 3 navire(s) », aucun refus ; aucun blocage malgré les avertissements. Le serveur ne dit rien de particulier des navires joués sans fenêtre ; le poste liste « aucune fenêtre connectée » pour les trois cabines (capture avant lancement). Non regardé après lancement : leur comportement (dérive, feux, AIS) ; aucun déclenchement.
- Erreurs : aucune ligne SCRIPT ERROR, Traceback ni refus du serveur (sorties et `.err` du poste A, du poste B et du serveur relues).
- Non montré : aucune fenêtre de cabine ; la notification des navires 1 et 2 n'est lisible qu'en texte du pilote (la capture 1c montre celle du troisième) ; temps déclenché.

## Références
Documents utilisés : `exercice_sans_cabine.md`, `exercice_sans_cabine_etude.md`, `Phileas/instructeur/instructeur.gd`.
Documents utiles : `docs/50_postes.md` § 10.2, § 11.11.
