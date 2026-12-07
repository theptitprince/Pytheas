<!-- ETDEL © 2026 — rapport : ARPA de Phileas Radar, mesures rapportées au CCRP (position de l'antenne compensée) (J20, 0.39.0) -->
# ARPA rapportée au CCRP : rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`, sur f98343f), contre le serveur du chantier `radar` (95774f4). Rien n'est commité.

## Ce qui est fait
- **`reseau/protocole.gd`** : `navires[].radars` lu dans la forme canonique, avec le défaut `[]`. La bande doit valoir « X » ou « S » ; x et y sont des nombres ; la hauteur est un nombre > 0. Le champ est porté par `DescriptionNavire.radars` (`Array[Dictionary]`), et l'en-tête est complété. `client_pytheas.gd` n'a pas changé : l'écran lit `client.navires`.
- **`poste/radar/arpa.gd`** :
  - `bras` : bras de levier (x, y) de l'antenne ;
  - `levier(cap)` : ce bras tourné par le cap ;
  - `relative_antenne()` : position relative à l'antenne.
  - **Relevé** : il vaut l'estime de O, plus `levier(cap du gyro du rayon)`, plus la mesure. Le clic d'acquisition reçoit le même levier au cap courant. La fenêtre d'extraction est posée autour de la position relative à l'antenne.
  - L'en-tête est mis à jour.
- **`poste/radar/ecran_radar.gd`** :
  - `_bras_antenne()` donne `radars[emetteur]` du navire conduit ; il est relu à chaque image, et un changement d'émetteur prend donc la nouvelle antenne. Chaque changement est écrit au journal : `PHILEAS radar : antenne TX A à x 76.00 m, y 0.00 m du CCRP`.
  - Les symboles, la sélection au clic et la clé d'essai `vrm_cible` sont placés à l'antenne.
- **Sans le champ** (serveur ancien, ou émetteur absent de la liste) : bras nul, donc aucune compensation, comme avant.

**Choix** :
- **Vitesse de l'antenne (v_O + r × bras)** : r n'est ni dérivé ni lissé, donc aucune `# ESTIME` à ajouter. Chaque relevé est corrigé par le levier tourné au cap du gyro de son propre rayon (`caps_lignes`), ce qui est exact relevé par relevé. La vitesse de l'antenne s'en déduit sans dériver le cap, donc sans retard ni bruit de dérivée.
- **Distance, relevé, CPA, TCPA et BCR (fiche, fiche multiple, alarme CPA)** : rapportés au CCRP (O), comme le demande MSC.192(79) § 5.9 ; la notice UG n'est pas disponible ici.
- **Symboles du PPI** : posés à l'antenne, parce que la vidéo garde l'antenne pour origine. Sinon un symbole tomberait à 76 m de son écho.

## Résultats, avant et après (lancements réels, NAV, 6 NM)
Les valeurs « avant » viennent de `phileas_radar_arpa_manoeuvres` (même code ARPA, journaux relus). La vérité est prise à l'antenne avant, en O après.

| Essai | Mesure | Avant | Après |
|---|---|---|---|
| Giration, barre 35° | fausse vitesse de la cible stoppée | 1,82 nd au plus ; au-dessus de 0,5 nd pendant 559 s | 0,58 nd au plus ; au-dessus de 0,5 nd pendant 27 s |
| | route relative, au plus (croiseur / rattrapé) | 28,4° / 34,2° | 2,6° / 3,2° |
| | CPA, au plus (croiseur) | 1,24 NM | 0,11 NM |
| | part dans la tolérance 3 min pendant la giration (stoppé / croiseur / rattrapé) | 11 / 15 / 8 % | 78 / 66 / 96 % |
| | retour dans le tableau 3 | 0 à 2 s | 0 à 2 s |
| 60° au pilote | fausse vitesse de la cible stoppée | 1,12 nd au plus ; au-dessus de 0,5 nd pendant 175 s | 0,59 nd au plus ; au-dessus de 0,5 nd pendant 7 s |
| | route relative, au plus (rattrapé) | 7,3° | 3,0° |
| | retour 3 min (stoppé / rattrapé) | 64 / 33 s | 2 / 0 s |
| Stop | fausse vitesse de la cible stoppée | 0,14 nd | 0,14 nd (aucune rotation, donc rien ne change) |
| `deux` (+60° et cibles qui manœuvrent) | retour 3 min (X / Y / Z) | 53 / 70 / 90 s | 70 / 60 / 1 s |
| | route vraie, au plus pendant (X / Z) | 44° / 31° | 46° / 32° |
| Ligne droite (`essai_radar_trafic`) | vitesse vraie de l'ARPA, avant et après, depuis le vecteur | ferry 10,04 nd, chalutier 4,99 nd | écart au plus 0,002 nd, route 0,01° |

- **Ligne droite** : l'essai « avant » est fait sur une copie de Phileas à f98343f (`git archive`, hors dépôt). L'écart maximal de CPA à la vérité passe de 0,024 à 0,067 NM sur le ferry, au tout premier relevé jugé (218 s), quand le vecteur vient de s'établir. Les erreurs de position sont identiques (44 à 50 m).
- **Dans `deux`** : ce qui reste vient des cibles qui manœuvrent (défaut 2). X perd du temps de retour (53 → 70 s), Z en gagne (90 → 1 s).

**Conditions des lancements** :
- 7 lancements, tous en parallèle ;
- 0 SCRIPT ERROR, 0 datagramme vidéo écarté ;
- aucune piste perdue ni permutée.

**TX B** : un lancement court avec `emetteur=1`. Le journal donne `antenne TX B à x 76.00 m` et 2 cibles poursuivies.

**Autres contrôles** :
- Essai des trames (`verifier_protocole.gd` du chantier `monde_phileas`, sur `chantiers\radar\pytheas\commun\exemples_protocole`) :
  - avant : 10 fautes (les sept `navires*.json` et les trois invalides) ;
  - après : **191 trames valides relues à l'identique, 231 invalides refusées, 0 faute**.
- Import Godot sans erreur.

## Détection de manœuvre remesurée (rien de changé)
- **Giration, pilote, stop** : mémoire courte jamais déclenchée, comme avant. La compensation n'a donc créé aucun déclenchement à tort.
- **`deux`** : sur X, un déclenchement à 364 s (362 s avant), soit 126 s après le début de son virage. Aucun sur Y ni sur Z.
- **Conclusion** : le défaut 2 (détection tardive) reste entier.

## Non vérifié
- **Un seul passage par essai.**
- **Navire à antennes décalées en y, ou à antennes X et S d'x différents** : l'E-Flexer a TX A et TX B à x = 76 m. Le changement d'émetteur n'est vérifié que par le journal.
- **Mouvement vrai (TM)** : le PPI est placé sur l'estime de O, alors que la vidéo est prise à l'antenne. En giration, l'origine de la vidéo dérive donc jusqu'à 2 × 76 m. Ce défaut existait déjà ; non mesuré.
- **Case CURSOR POSITION, EBL et VRM** : mesurés depuis le centre du PPI (l'antenne), pas depuis le CCRP.

## Questions (avec défaut)
1. **Origine de la vidéo au PPI** : sur les radars conformes à la CEI 62388, le CCRP est au centre et la vidéo est décalée de la position de l'antenne. Défaut : vidéo à l'antenne au centre, comme aujourd'hui ; symboles à l'antenne, valeurs de la fiche au CCRP. Faire pivoter le PPI sur le CCRP, avec EBL, VRM et curseur au CCRP, est un chantier d'affichage à part.
2. **Valeurs `radars` non arrondies** (30.799999999999997) : Phileas les lit telles quelles. Défaut : rien à faire côté Phileas.
3. **Outil `verifier_protocole.gd`** : il est seulement dans le chantier `monde_phileas`, absent de `radar_phileas`. Défaut : il entre dans Phileas à la fusion de `monde_phileas`.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`)
- `arpa_ccrp_giration_460s.png` : HDG 159°, la cible stoppée à 0,2 nd, les symboles sur les échos ;
- `arpa_ccrp_pilote60_300s.png`, `arpa_ccrp_stop_330s.png`, `arpa_ccrp_deux_360s.png`, `arpa_ccrp_trafic_322s.png` ;
- `arpa_ccrp_txb_100s.png`.

## Références
### Documents utilisés
- Tâche `.claude/taches/phileas_radar_ccrp.md` ;
- rapports `journal/phileas_radar_arpa_manoeuvres.md` et `journal/radar_antennes_protocole.md` ;
- `chantiers\radar\pytheas\commun\protocole.py` (`_bande_radar`, `_SCHEMA_DESCRIPTION_NAVIRE`) et `exemples_protocole\navires*.json` ;
- OMI MSC.192(79), § 5.9 et tableau 3.

### Documents utiles
- CEI 62388 éd. 2.0, 2013 (présentation et CCRP) ;
- Sperry Marine, *BridgeMaster E User Guide* 65800010A.
