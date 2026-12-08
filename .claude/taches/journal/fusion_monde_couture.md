<!-- ETDEL © 2026 — journal de fusion_monde, lot couture (base_couture, terre lue sur le bord), agent monde_socle, 08/12/2026 -->
# fusion_monde, lot couture : la terre lue sur le bord

## État pour une reprise
- 08/12, 18 h 30 : fini. Remède codé, essai passé, mesure avant/après faite sur les 134 coutures ordonnées (67 paires),
  commité ; rien ne tourne ; aucun verrou à moi. `base_couture base_poole base_southampton` passe dans les deux sens.

## 1. Cause et remède
- Cause : `terres_cotes` lisait la terre à `DECALAGE` = 0,5 m de part et d'autre du bord ; le morceau de terre de Poole
  (LNDARE de 0,257 m², 1,65 m le long du bord, 0,32 m de profondeur, à 1,7 à 2,7 mm du bord de 28 238,4 à 28 240,1 m)
  tombait en deçà de la sonde : « base_poole eau, base_southampton terre ».
- Remède (`base_couture.terre_sur_bord`) : la terre de chaque maître se lit au point du bord même, à `TOLERANCE_LIMITE`
  (2 cm) au plus. `terres_cotes` juge chaque tronçon ainsi ; `carte` aussi (la terre posée sur le bord passe avant la
  tranche lue à `DECALAGE`, qui reste pour les `DEPARE`, coupées à la limite). Aucun seuil changé.
- Essai : `outils/monde_socle/test_base_couture.py` (morceau de 1,65 m sur 0,32 m à 2 mm du bord : lu ; terre face à de
  l'eau : discordance gardée ; terre à 3 cm : hors du bord ; la sonde à 0,5 m le manque).

## 2. Mesure sur toutes les coutures
- Paires : `base_tuile.voisines` sur les listes `base` de `config/monde.toml` (36 fenêtres), dans les deux ordres comme
  la chaîne : 134 coutures ordonnées, aucune sautée (maîtres, MNT et dérivés présents partout). Avant = `base_couture.py`
  de e61c4e3, après = le remède, lancés à la suite sur les mêmes fichiers (dates des dérivés inchangées pendant chaque
  mesure, contrôlé sur les 134). `mnt` n'est pas touché : lancé une fois par couture, passé sur les 134.
- Verdicts : 132 coutures passées avant et après ; base_poole/base_southampton et base_southampton/base_poole :
  terres et côtes **arrêt → passée** (14 tronçons, terre des deux côtés 7, eau des deux côtés 7, terre sur 38 624 m).
  Aucune couture de « passée » à « arrêt ».
- Carte (liste, non arrêtante) : aucune couture n'a plus de longueur discordante ni plus de tronçons terre/eau après
  qu'avant. Changent (bande 3 ; m discordants, tronçons terre face à estran ou tranche) :

| couture (ordre de la chaîne) | discordant avant → après | tronçons terre/eau avant → après |
|---|---|---|
| base_poole / base_southampton | 72 → 64 m | 9 → 8 ; **5 m (28 237–28 242) et 6 m (30 353–30 359) → 1 + 2 m et 3 m** |
| base_southampton / base_poole | 69 → 60 m | 8 → 5 ; 5 m et 5 m → aucun au-delà de 3 m |
| base_southampton / base_solent | 186 → 177 m | 12 → 9 |
| base_solent / base_southampton | 185 → 178 m | 13 → 10 |
| base_solent / base_wight | 255 → 251 m | 5 → 2 |
| base_wight / base_solent | 253 → 250 m | 4 → 2 |
| base_poole / base_wight | 65 → 62 m | 3 → 1 |
| base_wight / base_poole | 70 → 67 m | 5 → 3 |
| base_flandre / base_opale ; inverse | 196 → 194 ; 195 → 193 m | 3 → 1 ; 3 → 1 |
| base_bessin / base_val_de_saire ; inverse | 8 → 6 ; 5 → 3 m | 3 → 1 ; 2 → 1 |
| base_caen / base | 3 → 1 m | 3 → 1 |
| base_beachy_head / base_hastings ; inverse | 44 → 42 ; 43 → 41 m | 2 → 1 ; 2 → 1 |
| base / base_fecamp ; base_fecamp / base | 9 → 8 ; 9 → 8 m | 1 → 0 ; 1 → 0 |
| base_dieppe / base_fecamp ; inverse | 13 → 12 ; 11 → 10 m | 1 → 0 ; 1 → 0 |
| base_douvres / base_hastings ; inverse | 5 → 4 ; 5 → 4 m | 1 → 0 ; 1 → 0 |
| base_hague / base_val_de_saire | 180 → 179 m | 1 → 0 |
| base_mers / base_baie_somme ; base_mers / base_dieppe | 9 → 8 ; 11 → 10 m | 1 → 0 ; 1 → 0 |
| base_solent / base_brighton | 1 → 0 m | 1 → 0 |

  Les 109 autres coutures : bloc carte identique ligne à ligne avant et après. Sur les 25 qui changent, ligne à ligne :
  seuls des tronçons terre face à estran ou tranche disparaissent ou se raccourcissent ; chaque tronçon listé après
  qui n'était pas listé tel quel avant est un morceau d'un tronçon d'avant, aux mêmes étiquettes ; aucun tronçon
  nouveau, aucune autre ligne changée (isobathes, bornes de l'estran, sondes).
- Tronçons terre/eau de plus de 3 m : sur les 134 coutures, il n'y en a qu'à base_poole/base_southampton avant (5 et
  6 m ; 5 et 5 m dans l'ordre inverse), aucun après ; aucune autre couture n'en a, ni avant ni après.
- Classes (§ 7.10.5) : une seule change, base_poole/base_southampton : la discordance de terres (hors classe, arrêt)
  disparaît ; les tronçons terre/estran de 5 et 6 m (hors classe à la lettre) deviennent des tronçons de 1 à 3 m, ce
  que la classe B nomme « tronçons obliques de 1 à 3 m » ; à l'orchestrateur de confirmer qu'ils y entrent. Il reste
  sur cette couture le tronçon de 48 m (29 930–29 978, estran contre 0–2 m), inchangé, déjà listé avant.

## 3. Non vérifié, limites
- Un tronçon entre deux bouts de côte plus court que 2 × `TOLERANCE_LIMITE` (4 cm) a son milieu à moins de 2 cm des
  deux côtes : il est lu terre des deux côtés. Non relevé sur les 134 coutures (longueurs non imprimées).
- La chaîne entière (`base_tuile`) n'est pas relancée : seules les étapes de `base_couture` sur les fichiers en place.
- Les tranches de la carte restent lues à `DECALAGE` (les `DEPARE` sont coupées à la limite) : les tronçons de 1 à 3 m
  sur côte oblique restent listés.

## Références
- Documents utilisés : `docs/30_monde.md` § 7.5.1, § 7.10.1, § 7.10.5 ; `.claude/taches/fusion_monde.md` ; journaux
  `fusion_monde.md` § 2.4 et `fusion_monde_base.md` ; `outils/monde_socle/base_couture.py`, `base_tuile.py` ;
  `outils/monde_s57/maitre_essai.py` (`TOLERANCE_LIMITE`).
- Documents utiles : `outils/monde_socle/test_base_couture.py` ; `outils/monde_s57/derives.py` (coupe des `DEPARE`).
