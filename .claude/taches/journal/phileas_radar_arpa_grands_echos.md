<!-- ETDEL © 2026 — rapport : Phileas Radar, ARPA sur les grands échos (terre, jetées) (J20, 0.39.0) -->
# ARPA sur les grands échos — rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`). Seul fichier modifié : `poste/radar/arpa.gd` (fins de ligne LF gardées). Rien de commité. Serveur du chantier `radar`, ports 47710–47712 (47410 était pris par un autre serveur), fenêtres à `--position -6000,-6000`, arrêts par PID. Scénario et scripts d'essai dans le dossier temporaire, hors dépôt.

## Ce qui est fait
- **Plus de refus** d'un écho qui touche le bord de la fenêtre. Les paliers de seuil restent (0, 6, 12, 18 dB) : un écho isolé à l'un d'eux donne son centre entier, comme avant.
- **Écho qui déborde à tous les paliers** : relevé au centre pondéré de la partie de l'écho comprise dans la porte. Cette partie part de la case candidate la plus proche de la prédiction. Le palier retenu est le plus haut qui laisse une partie dans la porte. `_echo` reçoit la porte en option. La partie qui touche le bord de la fenêtre y est comptée, sans aller plus loin.
- **Relevé tronqué dans le filtre** : il recale la position au gain courant, mais ne touche ni à la vitesse ni à la détection de manœuvre (`_filtrer(…, tronque)`).
- **En-tête et commentaires** mis à jour : en-tête, `MEMOIRE_MAX`, `PALIERS_DB`, `DEMI_ECHO`, `_extraire`, `_echo`. Le choix est marqué ESTIME, avec sa méthode.

## Pourquoi ce choix (même scénario, mêmes acquisitions)
- **v1, vitesse prise au gain courant** sur les relevés tronqués : le chalutier qui longe la jetée a permuté sur la terre. Il est parti à 21 nœuds au 172 et a glissé de 2,5 km le long de la côte.
- **v2, sans la détection de manœuvre** : des terres acquises partaient à 38–237 nœuds, et 4 sur 11 ont été perdues.
- **v4, vitesse au gain de la mémoire la plus longue** : le chalutier a encore permuté (4,8 nœuds au 185).
- **Retenu, position seule** : le chalutier garde sa route. Les terres restent à vitesse nulle tant que seuls des relevés tronqués arrivent.
- **Raison** : le centre d'une partie découpée par la porte suit la porte, et non la cible. Il ne mesure pas le mouvement.

## Résultats des contrôles
**Essai terre** (scénario temporaire) :
- ferry E-Flexer à 6 nœuds au 090, mode NAV, H UP, échelle 6 NM, LP 0,7 µs ;
- acquisition à 20 s, essai de 310 s ;
- même scénario et mêmes clics avant et après la modification.

| Cible | Avant | Après |
|---|---|---|
| Pointe de la Jetée Nord, 3,7 NM : jamais tronquée, isolée à un palier | 124 relevés sur 125, vecteur au 16ᵉ ; vitesse vraie finale 0,17 nœud, moyenne 0,30, au plus 1,37 après 16 relevés ; position stable à ±44 m | identique |
| Côte à −20°, 3,9 NM | 48 relevés sur 124 tours ; 0,10 nœud ; glissement de 5 m | identique |
| Chalutier à 4 nœuds au 000, qui passe à environ 115 m des musoirs | 109 relevés ; 3,83 nœuds au 359 ; moyenne 4,10, au plus 4,60 | 120 relevés, dont 7 tronqués ; 3,94 nœuds au 357 ; moyenne 4,49, au plus 5,16 |

**Terres qui débordent à tous les paliers** (après seulement ; 12 acquisitions sur la côte Est, les hauteurs, les îles et le port) :
- **Côte, 4 pistes** (12 à 118 relevés tronqués) : vitesse finale 1,07 à 1,48 nœud, moyenne 0,37 à 1,10 nœud ; glissement de 88 à 303 m en 5 min.
- **Côte droite**, piste à −31° : vitesse de 11,9 nœuds prise sur un pic non tronqué, puis gardée. La piste a glissé de 2,1 km le long de la côte.
- **Hauteurs** (18,8°) : moyenne 7,9 nœuds, au plus 24,7, finale 2,0 nœuds ; glissement de 1,7 km.
- **Île** : 2,6 nœuds en fin d'essai ; glissement de 1,1 km.
- **Une piste perdue à 72 s** (113 nœuds) : ce sont des pics non tronqués pendant l'acquisition.
- **Coude terre-plein / Jetée Sud** : aucun relevé, LOST TARGET à 32 s. Cause non élucidée (clic hors de l'écho, ou seuil de la médiane).

**Non-régression, navires** (`essai_radar_trafic.toml`, 12 nœuds au 000) : résultats identiques avant et après, au bit près. Aucun relevé tronqué.
- **Ferry** : 125 relevés, 9,98 nœuds au 270. Vérité : 10 nœuds au 270,1. CPA 0,028 NM, TCPA 9,95 min.
- **Chalutier** : 124 relevés, 5,01 nœuds au 360. Vérité : 5 nœuds au 000. CPA 0,219 NM, TCPA 15,78 min.
- Le scénario A de la passe ARPA précédente était temporaire et n'existe plus. La comparaison porte donc sur ce scénario-ci, avant et après.

**Coût d'extraction** (sans journal, puisque le journal coûte environ 4 ms par ligne) :
- Le PC faisait tourner une quinzaine d'autres serveurs pendant les mesures : bruit d'environ ±20 %.

| Essai | Avant | Après |
|---|---|---|
| 2 navires | 0,59 et 0,69 ms par tour (296 et 347 µs par extraction) | 0,72 ms (367 µs) |
| 3 cibles de l'essai terre | 0,73 ms (248 µs) | 0,87 ms (286 µs) |
| 12 terres | 1,38 ms (308 µs) ; une partie des pistes perdues | 4,0 ms (389 µs) ; pistes gardées |

**Import et lancement** :
- `--check-only` et `--import` sans erreur ;
- 16 lancements réels, 0 SCRIPT ERROR.

**Captures** (`D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`) :
- `arpa_terre_jetee_chalutier_6nm.png` : chalutier aux musoirs ; fiche de la pointe de jetée, SOG 0,2 nœud ;
- `arpa_terre_cote_11_cibles_6nm.png` : 11 pistes sur la terre.

## Non vérifié
- **Navire dans un fouillis de mer** : pas de scénario avec mer formée. Le chemin des échos isolés à un palier est inchangé, mais il n'a pas été essayé dans le fouillis.
- **La « jetée d'environ 2 km » d'ETDEL** : non retrouvée dans la zone d'essai, dont les jetées font environ 280 m. Le cas a été essayé sur la côte et le front du port, qui débordent la fenêtre.
- **Autres situations** : mode LOG-W ; échelles autres que 6 NM ; navire accolé à quai à l'arrêt.

## Questions (avec leur défaut)
1. **Relevé tronqué : position seule**, sans vitesse ni manœuvre. Défaut : tel quel.
2. **Piste glissant le long d'une côte** à la vitesse prise sur un pic (11,9 nœuds, 2 km en 5 min). Défaut : accepté (question 50, « le relevé peut glisser »).
3. **Seuil « médiane + 13,6 dB » sur une terre qui remplit la fenêtre** : une piste de côte n'a un relevé qu'un tour sur deux ou trois. Défaut : tel quel.
4. **Palier du relevé tronqué** : le plus haut qui laisse une partie dans la porte. Défaut : tel quel.
5. **Pour l'agent principal** : clore la question 50 de `docs/20_instruments.md` avec ces choix.

## Références
### Documents utilisés
- Tâche `.claude/taches/phileas_radar_arpa_grands_echos.md` ; rapports `journal/phileas_radar_arpa.md` et `journal/phileas_radar_cibles_impulsion.md`.
- `docs/20_instruments.md` § 6.3 et question 50.
- Sperry, *BridgeMaster E User Guide* 65800010A, ch. 7–8 ; OMI MSC.192(79) § 5.25.

### Documents utiles
- Brookner E., *Tracking and Kalman Filtering Made Easy*, Wiley, 1998 (filtre g-h).
- Mayara, `docs/internals/arpa.md` (Apache-2.0).
