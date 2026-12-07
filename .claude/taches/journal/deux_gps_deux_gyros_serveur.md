<!-- ETDEL © 2026 — rapport de l'étape 1 (serveur) de la tâche « deux GPS et deux gyros » -->
# Deux GPS et deux gyros — étape 1, serveur (agent capteurs)

Dépôt `D:\CLAUDE_CODE\_SIMU\Pytheas`, branche main, départ 00718fe propre. Aucun commit. Contrat commun suivi, corrigé
par l'agent principal sur un point (§ 4.8 : pas de code de compatibilité pour les sessions archivées ; voir
« Retiré après correction »).

## Fichiers

Code (versionné) :
- `pytheas/commun/protocole.py` : `INSTRUMENT_GPS1`, `INSTRUMENT_GPS2`, `INSTRUMENT_GYRO1`, `INSTRUMENT_GYRO2` ;
  `INSTRUMENTS` (10 noms) ; `INSTRUMENTS_ANCIENS` ; `AFFICHEURS` (codes d'afficheur) ; `NUMEROS_CAPTEUR = (1, 2)` ;
  `SOURCES_CAP = ("gyro1", "gyro2", "magnetique")` ; fonction `lire_instruments` ; lecteur `_numero_capteur` ;
  `_PLACE` et `affectation` : champs `gps`, `gyro`. `INSTRUMENT_GPS`/`INSTRUMENT_GYRO` gardent `"gps"`/`"gyro"`
  (rôles de fenêtre, codes d'afficheur).
- `pytheas/commun/PROTOCOLE_RESEAU.md` : historique 0.31.0, `preparation`, `pilote`, `etat_pilote`, `afficheur`,
  `configurateur`, `affectation`, `instruments`, datagrammes NMEA, constantes, § 11 trames d'exemple.
- `pytheas/commun/nmea.py` : sources `GP0001`/`GP0002`, `HE0001`/`HE0002`, clés `gps1`… ; forme brute sans `GP0002`
  ni `HE0002` ; message AIS 1 sur le premier GPS et le premier gyro en service ; lecteur : source → capteur, date tenue
  par récepteur GPS.
- `pytheas/commun/exemples_nmea/` : clés renommées (`gps_450`, `gyro_450`, `publie_depriest_gga_rmc`,
  `sommes_fausses_450`, `tous_brut`) ; ajouts `gps2_450`, `gyro2_450` (.txt et .json).
- `pytheas/commun/exemples_protocole/` : 18 trames mises à jour (nouveaux noms, défauts), ajouts `affectation_capteurs`,
  `configurateur_disposer_capteurs`, `pilote_gyro2`, refus `invalides/affectation_gps_3`,
  `invalides/configurateur_place_gyro_0`.
- `pytheas/commun/bibliotheque.py` : `[[navires]] instruments` d'un scénario enregistré lu par `lire_instruments`.
- `pytheas/serveur/capteurs/mesures.py` : `INSTRUMENTS` pris au protocole ; GPS 1/2 et GYRO 1/2 mesurés chacun s'il est
  en service (même mesure, `shortcut:` vers J16) ; anémomètre sur le premier GPS et le premier gyro en service.
- `pytheas/serveur/pilote.py` : sources `gyro1` (défaut), `gyro2`, `magnetique` (constantes et docstrings seulement).
- `pytheas/serveur/flux.py` (cadence AIS sur le premier GPS et gyro), `serveur/reseau.py` (afficheur validé sur
  `AFFICHEURS`), `serveur/cabines.py` (places `gps`/`gyro`, anciens noms des configurations enregistrées),
  `serveur/monde.py` (docstring).

Tests (hors git) : `tests/capteurs/test_capteurs_doubles.py` (nouveau) ; mis à jour `tests/capteurs/test_mesures.py`,
`test_anemometre.py`, `test_pilote.py`, `tests/serveur/test_instructeur_cabines.py` (+3 essais),
`tests/serveur/test_pilote_source.py` (lent).

## Choix

1. **Anciens noms lus seulement dans les fichiers d'ETDEL** : scénarios enregistrés (`bibliotheque.lire_scenario`) et
   configurations de cabine enregistrées (`cabines.normaliser`, qui lit aussi `etat.json` et les messages du
   configurateur). Pas dans `lire_message` (la forme canonique garde les chaînes reçues), pas dans la préparation reçue
   (aucun ancien poste) : un nom hors de `INSTRUMENTS` y rend le navire invalide, comme avant. Le serveur n'écrit que
   les nouveaux noms.
2. **Source du pilote** : `gyro1`, `gyro2`, `magnetique` ; `gyro` est refusé comme toute source inconnue. Un état sans
   champ « source » (0.15.x) se lit GYRO 1. Pas de compatibilité de rejeu (§ 4.8).
3. **Codes d'afficheur** : constante `AFFICHEURS` (les huit anciens noms) ; le message `afficheur` est validé dessus
   (`gps` accepté, `gps1` refusé).
4. **Capteur d'une place** : `NUMEROS_CAPTEUR = (1, 2)`, contrôlé au protocole (« l'un de 1, 2 attendu ») et au
   configurateur ; les configurations enregistrées écrivent `gps`, `gyro` par place.
5. **NMEA** : même phrase (talker GP, HE) pour les deux capteurs, seul le bloc `s:` change ; une phrase sans source
   (forme brute) se lit comme celle du capteur 1 ; une date par récepteur (RMC, ZDA).
6. **Non touchés** : `CHANGELOG.md` (hors des fichiers délégués), `installation/NOTICE_OPENCPN.md`, exemples
   `bibliotheque/cabines/*.toml` (ils listent encore `"gps"`, `"gyro"` et se lisent GPS 1 et 2, GYRO 1 et 2).

## Retiré après correction de l'agent principal

- `ParametresPilote.source`, `pilote_initial` partant de cette source : retirés (`SOURCE_DEFAUT` = `gyro1`).
- `outils/rejouer.py` (ligne et texte de la source de départ « gyro ») et `serveur/journaux.py`
  (`navires[].pilote.source` de `session.json`) : rendus tels qu'à 00718fe.
- `lire_source_cap` (protocole) et ses appels dans `pilote.source`, `borner_reglage`, `regler`, `source_retenue` :
  retirés ; `regler` et `source_retenue` rendus tels qu'à 00718fe.
- Lecture des anciens noms dans la préparation reçue (`serveur/salle.py`) : retirée, fichier rendu tel qu'à 00718fe.
- « Journal », « ancien poste », « gyro lu gyro1 » : retirés des docstrings, de `PROTOCOLE_RESEAU.md` et des
  commentaires.
- Essais retirés : `test_ancienne_source_du_cap_lue_gyro1`, `test_etat_ancien_lu_gyro1_sans_etre_reecrit`,
  `test_reglage_ancien_journalise_ecrit_comme_alors`, `test_pilote_d_une_session_anterieure_a_gyro1_gyro2_au_bit_pres`
  (`tests/noyau/test_determinisme.py` rendu à son état d'origine), cas « gyro » accepté de `test_pilote.py`
  (`gyro` est maintenant dans les sources refusées). Les essais serveur passent aux nouveaux noms.
- Trames d'exemple : rien à retirer (aucune trame ne portait la source `gyro` ; la lecture canonique ne valide pas la
  source, refusée par le serveur) ; toutes les trames valides relues à l'identique, tous les refus refusés.

## Vérifications (sorties réelles)

Suite rapide, depuis `Pytheas` : `.venv/Scripts/python.exe -m pytest -q -m "not lent" -p no:cacheprovider`, après le
retrait (les constantes de `Phileas/reseau/protocole.gd` recopiées entre-temps par l'agent principal) :

```
2405 passed, 166 deselected, 4 xfailed in 142.79s (0:02:22)
```

Avant tout changement : suite verte (2 min 14 s). Essai lent touché, après le retrait :
`pytest tests/serveur/test_pilote_source.py` : `4 passed in 21.32s` (GYRO 1 et GYRO 2 hors service, mode cap refusé,
alarme, magnétique, session rejouée au bit près).

Lancement réel (avant le retrait ; le retrait ne touche ni les capteurs ni le NMEA) :
`python -m pytheas.serveur --scenario pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --sans-nmea
--port-tcp 0 --port-udp 0 --sans-journaux --cle-fichier <temporaire>`, fenêtre `gp170,navipilot` abonnée, arrêt par
`Popen.kill` sur le PID 23036 seulement :

```
sources NMEA : {'AI0001': ['AIVDO'], 'GP0001': ['GPGGA', 'GPRMC', 'GPVTG', 'GPZDA'], 'GP0002': ['GPGGA', 'GPRMC',
'GPVTG', 'GPZDA'], 'HC0001': ['HCHDG'], 'HE0001': ['HEHDT', 'HEROT'], 'HE0002': ['HEHDT', 'HEROT'], 'II0001': ['IIRSA',
'IIXDR'], 'SD0001': ['SDDBT', 'SDDPT'], 'SD0002': ['SDDBT', 'SDDPT'], 'VD0001': ['VDVBW'], 'WI0001': ['WIMWD', 'WIMWV']}
pilote gyro2 : gyro2
afficheur gps : accuse
afficheur gps1 : {'type': 'erreur', 'id': 5, 'message': 'afficheur : instrument « gps1 » inconnu (gps, gyro, ...)'}
```

Essais demandés, où ils sont :
- lecture des anciens noms (fichiers d'ETDEL) : `test_capteurs_doubles.py::test_anciens_noms_lus`,
  `test_instructeur_cabines.py::test_configuration_enregistree_garde_gps_et_gyro_lit_les_anciens_noms` ;
- GPS 2 seul en service (GP0002 émis, GP0001 non) : `test_capteurs_doubles.py::test_gps2_seul_emet_gp0002_pas_gp0001`
  et, par le vrai réseau, `test_instructeur_cabines.py::test_gps2_seul_en_service_emet_gp0002_pas_gp0001` ;
- forme brute sans GP0002 ni HE0002 : `test_forme_brute_sans_gp0002_ni_he0002` ;
- pilote sur GYRO 2 et GYRO 2 hors service : `test_pilote_sur_gyro2`, `test_pilote_gyro2_hors_service_refuse_puis_perdu` ;
- place avec `gps = 2` : `test_instructeur_cabines.py::test_place_sur_gps2_et_gyro2` (affectation `gps` 2, `gyro` 2 ;
  `gyro` 3 refusé) ;
- rejeu d'une session ancienne au bit près : retiré (§ 4.8) ; le rejeu d'une session du nouveau code reste vérifié
  (`test_pilote_source.py`, `test_sessions.py`) ;
- trames d'exemple NMEA relues en Python à leurs mesures : `test_trame_d_exemple_relue_a_ses_mesures` (17 trames).

Banc d'essais non concerné : physique intacte.

## Pour les agents du poste (Phileas), en plus du contrat

Constantes : recopiées dans `protocole.gd` par l'agent principal (`test_constantes_communes_identiques` passe).
`INSTRUMENT_GPS`/`INSTRUMENT_GYRO` (`"gps"`/`"gyro"`), `FENETRES_INSTRUMENTS` et `FENETRES_RETIREES` ne changent pas.

Lecture des anciens noms : faite par le serveur (scénarios et configurations de cabine enregistrés) ; le poste ne
reçoit que les nouveaux noms. Source du pilote : `gyro1`, `gyro2`, `magnetique` seulement (`gyro` refusé).

Schémas : `places[]` et `affectation` gagnent `gps` et `gyro` : entier, facultatif, défaut 1, forme canonique en
flottant (1.0, 2.0), refusé hors de 1 et 2 (motif « l'un de 1, 2 attendu »). Trames d'exemple à relire : voir
`PROTOCOLE_RESEAU.md` § 11 (0.31.0), dont `affectation_capteurs`, `configurateur_disposer_capteurs`, `pilote_gyro2`,
refus `affectation_gps_3`, `configurateur_place_gyro_0`.

Messages :
- `afficheur.instrument` et l'« instrument » de `afficheurs_allumes` : codes de `AFFICHEURS` (`gps`, `gyro`…), jamais
  `gps1` (refusé) ; l'afficheur d'un GPS 2 garde le code `gps`, la copie le distingue.
- `pilote.source` : source hors service : accusé avec `source` inchangée (passage refusé) ou `source_absente` vrai
  (mode cap refusé), alarme `pilote:source` comme aujourd'hui.
- `instruments.navire.instruments` : publié seulement s'il n'est pas `INSTRUMENTS` ; un capteur absent de la liste est
  hors service : écran noir.
- `preparation` envoyée par l'instructeur : noms de `INSTRUMENTS` (un autre nom rend le navire invalide) ; la liste
  revient dans l'ordre de `INSTRUMENTS`.
- `configurateur` `disposer` : `places[].gps`, `places[].gyro` ; `cabines` rend les places avec `gps`, `gyro` (entiers
  1 ou 2) et `instruments` aux nouveaux noms.

NMEA (`nmea.gd`) : source `GP0002` → mesures `gps2`, `HE0002` → `gyro2`, toute autre source et la forme brute →
`gps1`, `gyro1` ; une date par récepteur (RMC, ZDA) ; trames communes `gps2_450`, `gyro2_450`, clés `gps1`, `gyro1`
dans `gps_450`, `gyro_450`, `publie_depriest_gga_rmc`, `sommes_fausses_450`, `tous_brut` ; `TOLERANCES` par nom de
capteur. Les deux capteurs d'une sorte émettent les mêmes phrases aux mêmes cadences.

Le serveur fait déjà AIS (message 1, cadence) et vent vrai de l'anémomètre sur le premier GPS et le premier gyro en
service (GPS 1, sinon GPS 2) ; un calcul du poste (prédicteur, ECDIS, radar) prend le GPS et le gyro de sa place
(`affectation.gps`, `affectation.gyro` ; GPS 1 et GYRO 1 sans place).

## Reste à faire hors de l'étape 1

- Agent principal : `CHANGELOG.md` (« En cours »), proposition : « **Deux GPS et deux gyros** (§ 6.5) : GPS 1 et
  GPS 2, GYRO 1 et GYRO 2, chacun en service ou non au poste instructeur ; NMEA `GP0002` et `HE0002` ; pilote sur
  GYRO 1, GYRO 2 ou le magnétique ; chaque place d'une cabine montre son GPS et son gyro ; scénarios et configurations
  de cabine enregistrés aux anciens noms `gps`, `gyro` lus. » ; `docs/20_instruments.md` § 6.2 (table : `gps1`,
  `gps2`, `gyro1`, `gyro2`), § 6.5 (liste `INSTRUMENTS`), § 6.6 (sources GP0002, HE0002 ; forme brute), § 6.9
  (sources du cap).
- `installation/NOTICE_OPENCPN.md` : au format 450, OpenCPN reçoit GP0001 et GP0002, HE0001 et HE0002 (même mesure
  jusqu'à J16) ; en brut, GPS 1 et GYRO 1 seuls. À dire dans la notice si l'agent principal le juge utile.
- Étape 2 : `nmea.gd`, postes ; étape 2 bis : instructeur.

## Références

### Documents utilisés
- `.claude/taches/deux_gps_deux_gyros.md` (tâche et contrat commun) et la correction de l'agent principal (§ 4.8).
- `docs/00_cadre.md` § 4.4, § 4.5, § 4.7, § 4.8 ; `docs/20_instruments.md` § 6.2, § 6.5, § 6.6, § 6.9, § 6.10.
- `pytheas/commun/PROTOCOLE_RESEAU.md` ; IEC 61162-450 éd. 2 (2018), bloc d'étiquette `s:` (talker + instance).

### Documents utiles
- `docs/90_organisation.md` § 14 et § 15 (étapes, feuille de route, J16 : capteurs sur mesures).
- `docs/recherches/j9a_capteurs_nmea.md` (phrases et périodes NMEA).
