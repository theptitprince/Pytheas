<!-- ETDEL © 2026 — rapport : Phileas Radar, tout l'affichage rapporté au point de référence commun (CCRP) (J20, 0.39.0) -->
# Affichage rapporté au CCRP : rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`, sur d190fab), serveur du chantier `radar` (95774f4). Rien n'est commité ; seuls `poste/radar/` changent (`ecran_radar.gd`, `arpa.gd` (en-tête et commentaires), `ppi.gdshader` et `trainees_vraies.gdshader` (commentaires)).

## Ce qui est fait
- **Origine au CCRP** : `_navire_ecran()` est désormais le CCRP (O). En partent : symbole, ligne de foi, cercles, VRM, EBL, curseur (distance, relèvement, TTG, LAT/LON), index parallèles, vecteur propre.
- **Vidéo décalée** du bras de levier de l'émetteur choisi (`_levier_ecran()`, uniforme `decalage` du PPI = CCRP + bras) :
  - en H UP, fixe : (y, −x) ;
  - en N UP, tourné du cap porté par la vidéo, en RM comme en TM.
- **Traînées** :
  - traînées vraies (RM(T), TM) écrites et lues depuis l'antenne, à sa vraie place : `ancre_rel` = estime du CCRP + bras − ancre ;
  - traînées relatives en N UP RM(R) : elles passent sur l'image du fond, centrée sur le CCRP qu'elle suit (`_image_trainees()` = 2), donc rapportées au CCRP ;
  - en H UP, l'image polaire reste, exacte puisque le bras y est fixe.
- **ARPA** :
  - symboles, vecteurs, sélection au clic et `vrm_cible` passent sur `relative` (CCRP) ; la fenêtre d'extraction reste sur `relative_antenne` ;
  - le clic d'acquisition est ramené à l'antenne (point cliqué − `levier(hdg)`) ;
  - les acquisitions d'essai (`acquerir=`) restent données depuis l'antenne, pour garder les scénarios d'essai.
- **Portée de vidéo demandée** : elle couvre le cercle depuis l'antenne, à `MARGE_COUVERTURE` près (1 %, `# ESTIME`).
  - Avec l'E-Flexer (76 m), l'échelle supérieure est demandée en deçà de 6 NM.
  - Quand l'impulsion est laissée au serveur, celle de l'échelle affichée est envoyée (`IMPULSION_ECHELLE`, copie d'`IMPULSION_AUTO` d'`antenne.py`), pour que l'image ne change pas : SP 0,15 µs à 1,5 NM, vérifié.
  - Le décentrage et le TM en profitent aussi : avant, 1,2 µs en TM à 6 NM.
- **Sans `radars`** (serveur ancien) : bras nul, donc l'affichage d'aujourd'hui (par construction).
- **En-têtes** d'`ecran_radar.gd` et d'`arpa.gd` mis à jour.
- **Clés d'essai ajoutées** : `hl=1` (HL tenu), `releves_ecran=période@dossier` (image et repères de l'écran au journal, ligne `ECRAN;`). `vrm_cible` pose aussi l'EBL 1 et le curseur sur la cible.

## Résultats, avant / après
**Conditions** :
- 30 lancements réels, tous à `--position -6000,-6000`, 1600 × 900 ;
- 0 SCRIPT ERROR, 0 datagramme écarté ; import Godot sans erreur.
- « Avant » = d190fab avec les seules clés de mesure.

**Mesure** : centre de l'écho mesuré sur l'image (HL tenu, niveaux ≥ 3/7), rapporté au CCRP, contre la vérité du flux `etat` à l'heure du rayon. C'est la lecture d'un curseur posé sur le centre de l'écho. L'écho fixe est le pétrolier stoppé de `essai_radar_manoeuvre_porteur.toml`. À 1,5 NM, j'ai utilisé une variante hors dépôt de ce scénario, avec le pétrolier seul à 1,4 NM.

| Écho fixe, écart à sa position vraie depuis le CCRP | Avant | Après |
|---|---|---|
| 6 NM, H UP RM(R), ligne droite (moy / max) | 97 / 103 m | 22 / 30 m |
| 6 NM, H UP RM(R), giration (médiane / p95) | 72 / 103 m | 40 / 52 m |
| 6 NM, N UP RM(T), ligne droite | 97 / 103 m | 22 / 29 m |
| 6 NM, N UP RM(T), giration | 75 / 105 m | 24 / 35 m |
| 6 NM, N UP TM, giration (vidéo 12 NM, 1,2 µs) | 79 / 125 m | 46 / 54 m |
| 1,5 NM, H UP RM(R), ligne droite | 75 / 77 m | 2,4 / 5,4 m |
| 1,5 NM, H UP RM(R), giration (médiane / p95) | 74 / 81 m | 7,7 / 23 m |
| 1,5 NM, N UP TM, giration | 71 / 86 m | 2,8 / 12 m |
| Trafic 1,5 NM N UP RM(T), chalutier / ferry (cibles en route) | 70 / 93 m | 4,9 / 4,1 m |
| LAT/LON du curseur sur le symbole, 1,5 NM, H UP et TM | 77 à 99 m | 10 à 15 m |

- **Composante avant** : elle passe de −73 à −112 m à environ 0. Ce qui reste à 6 NM (+14 à +42 m) est radial : le centre de l'écho est au-delà du centre du navire, de l'ordre d'une demi-impulsion (0,7 à 1,2 µs). La même chose explique le chalutier du trafic à 6 NM, droit devant : 34 m avant, 44 m après. Avant, le bras de −76 m masquait en partie ce biais.
- **H UP en giration** : l'image tourne entre deux passages de l'antenne. Il reste un étalement en gisement (jusqu'à 2° par tour), présent avant comme après ; le maximum isolé de 183 m en vient.

**Dérive de la vidéo en TM pendant la giration** (écho fixe sur le fond, étendue / plus grand écart à la médiane) :
- 6 NM : 161 × 154 m / 91 m avant, **35 × 27 m / 27 m** après (1 px = 29,5 m) ;
- 1,5 NM : 131 × 130 m / 106 m avant, **14 × 15 m / 13 m** après.
- Le reste vient de l'âge du rayon : la vidéo est tracée depuis l'antenne du moment, et non depuis celle du rayon. Cela fait au plus v × 2,5 s, soit 8 à 15 m.

**Traînées vraies autour de l'écho fixe en giration** (surface moyenne / max) :
- 6 NM RM(T) : 1 548 / 7 809 m² avant, 417 / 3 471 m² après ;
- 6 NM TM : 2 237 / 12 147 m² avant, 272 / 1 735 m² après ;
- 1,5 NM TM : 4 459 / 10 087 m² avant, 240 / 488 m² après.
- Après, il ne reste que les pixels de bord de l'écho : médiane 0 à 6 NM, environ 4 px à 1,5 NM.

**Écho sous son symbole ARPA** :
- 1 à 3 px en RM et en TM, avant comme après ;
- en H UP pendant la giration, environ 100 m à 6 NM avant comme après : le symbole est tourné du gyro du moment, l'écho du cap de son rayon.

**VRM, EBL et curseur sur l'écho** (captures, `vrm_cible`) :
- TM 6 NM : VRM 3,04 NM, EBL 153,5° T, curseur 3,02 NM 153,6° T, fiche 3,0 NM 153,5°.
- 1,5 NM : VRM 0,94 NM, EBL 105,3° T, curseur 0,94 NM 105,3° T, fiche 0,93 NM 104,9°.

**Acquisition par un clic sur l'écho** (clic simulé, 1,5 NM) : cible acquise ; le premier relevé tombe à 2 m du point cliqué.

**Non-régression de l'ARPA** :
- **Ligne droite**, trafic à 6 NM, contre d190fab et contre le lancement du rapport `phileas_radar_ccrp` : 10,04 et 4,99 nd, écart au plus 0,002 nd, route 0,02°.
- **Giration**, barre 35° à 6 NM :

| Mesure | Rapport | Après | d190fab, même séance |
|---|---|---|---|
| Fausse vitesse de la cible stoppée, au plus | 0,58 nd | 0,58 nd | 0,57 nd |
| Durée au-dessus de 0,5 nd | 27 s | 27 s | 27 s |
| Route relative, au plus (croiseur / rattrapé) | 2,6° / 3,2° | 2,6° / 3,3° | 2,8° / 3,2° |
| Part dans la tolérance 3 min (stoppé / croiseur / rattrapé) | 78 / 66 / 96 % | 78 / 66 / 96 % | 80 / 67 / 97 % |

  Seule la vitesse relative au plus du croiseur passe de 1,20 à 1,26 nd. Le code d'avant (d190fab) donne aussi 1,26 nd dans la même séance : c'est un écart d'un lancement à l'autre, pas un effet du changement.

## Écarts à la notice et à la norme
- **Notice BME** : elle ne parle pas du CCRP. L'écart est voulu, au profit de MSC.192(79) § 5.9 (décision d'ETDEL).
- **Bord du cercle vidéo** : jusqu'à 1 % du rayon peut rester sans vidéo du côté opposé à l'antenne, soit 2,7 px à 6 NM avec l'E-Flexer. Le protocole n'admet que les échelles du radar.
- **N UP** : le bras est tourné du cap du dernier rayon, et non de celui de chaque rayon. L'écart vaut au plus le bras × la giration d'un tour, soit environ 3 m.

## Non vérifié
- **Un seul passage par essai.**
- **Antennes décalées en y, et TX B.**
- **Échelles 0,25 à 0,75, 3, 12 et 24 NM.**
- **Index parallèles et saisie d'EBL et de VRM à la souris réelle** : ils passent par `_navire_ecran()` et `_polaire()`, inchangés.
- **Serveur sans `radars`** : non relancé.
- **Mesure à 6 NM** : elle est limitée par le pixel (29,5 m).
- **Échos parasites** : un faible écho vu à 0,9 NM au 020 dans la variante à 1,5 NM, à la distance du pétrolier, est un écho vivant de la vidéo du serveur (lobe secondaire probable) ; ce n'est pas un artefact de Phileas. Non élucidé.

## Questions (avec défaut)
1. **Marge de couverture** : 1 % du rayon. Défaut : gardée. L'alternative serait une portée de vidéo libre dans le protocole, à décider par l'agent principal.
2. **Table `IMPULSION_ECHELLE`** : elle est recopiée du serveur. Défaut : gardée, à tenir à jour avec `antenne.py` ; sinon, le protocole pourrait porter « impulsion de l'échelle N ».
3. **TM, âge du rayon** : la vidéo est tracée depuis la position du moment (au plus 15 m à 12 nd). Défaut : laissé tel quel ; le corriger demande la position de l'antenne pour chaque rayon dans le shader.
4. **Acquisitions d'essai (`acquerir=`)** : elles restent rapportées à l'antenne. Défaut : oui, pour garder les scénarios d'essai.
5. **Biais radial des échos** : le centre d'un écho est au-delà du point de référence de la cible (+14 à +42 m à 6 NM, LP), et il se voit désormais dans la fiche. Défaut : rien, un vrai radar fait de même.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`)
- `ccrp_affichage_nup_tm_6nm_giration_460s.png` et `…_avant.png` ;
- `ccrp_affichage_hup_rmr_1.5nm_giration_460s.png` et `…_avant.png` (avant : VRM et symbole à l'antenne, MP) ;
- `ccrp_affichage_nup_tm_1.5nm_giration_460s.png` ;
- `ccrp_affichage_nup_rmr_1.5nm_traineesR_460s.png` (traînées relatives en N UP) ;
- `ccrp_affichage_nup_rmt_1.5nm_trafic_700s.png`.

## Références
### Documents utilisés
- Tâche `.claude/taches/phileas_radar_affichage_ccrp.md` ; rapports `journal/phileas_radar_ccrp.md` et `journal/phileas_radar_arpa_manoeuvres.md`.
- OMI, résolution MSC.192(79), § 5.9 (CCRP).
- `chantiers\radar\pytheas\serveur\capteurs\radar\antenne.py` (`IMPULSION_AUTO`, `ROTATION_TR_MIN`) et `processus.py` (heure et pose des rayons) ; `PROTOCOLE_RESEAU.md` (message `radar`, portée parmi les échelles).
- Scénarios `essai_radar_trafic.toml` et `essai_radar_manoeuvre_porteur.toml` (chantier `radar`).

### Documents utiles
- CEI 62388 éd. 2.0, 2013 (présentation, CCRP).
- Sperry Marine, *BridgeMaster E User Guide* 65800010A.
