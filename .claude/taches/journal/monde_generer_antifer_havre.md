<!-- ETDEL © 2026 — journal monde_generer_antifer_havre (agent monde_3d) -->
# Compte rendu : `generer --zone` sur Antifer et Le Havre

## Causes
- **Le Havre, « bâti collé : 28 fichiers pour 9 placements » : vrai échec**, reproduit sur `build/` stable.
  - Le maître du Havre couvre plus que le MNT de sa zone (tuiles 600–605 × 470–472).
  - `decouper` passait tout le bâti à `bati.construire` : 19 fichiers `bati_*.glb` étaient écrits hors de l'emprise, sans tuile ni placement.
  - Hors du MNT, le sol du monde n'est pas connu. Les bâtiments de ces tuiles avaient un sol faux (jusqu'à 357 m) et 9 162 étaient comptés « faîtage sous le sol ».
  - L'outil avait tort, pas le contrôle.
- **Le Havre, ensuite :** le bilan « objets du maître » ne connaissait pas les 14 remarquables que `placements` écarte déjà (« non posé, hors du MNT de la zone » : Hève, Sainte-Adresse).
- **Antifer :** les 4 `SILTNK_P` des bacs (ANT-SILTNK-0002 à 0005) n'ont ni modèle ni `x3d_dans`.
  - Chacun est dans l'emprise d'un `SILTNK_A` (0010 à 0013), que le bâti collé construit comme une cuve.

## Corrections (commit bf59821 sur `chantier/3D`, `outils/monde_3d/generer.py` seul)
1. **Bâti hors du MNT non construit.** `decouper` passe à `bati.construire` une fonction de tuile qui rend (None, None) hors de l'emprise du MNT. Le bâtiment reçoit alors le motif « hors des tuiles écrites », le même mécanisme que la pyramide (`monde.py`, qui le construit). La liste détaillée des motifs du contrôle n'énumère pas ces identifiants.
2. **Bilan, modèle hors du MNT.** Un objet à `x3d_modele` hors du MNT est classé « non posé : modèle hors du MNT de la zone (placements), monde.py le pose ».
   - La règle passe après le balisage et les obstacles : les bouées et voyants restent « livré par balisage.json ».
   - La condition est celle de `placements`.
3. **Bilan, `SILTNK_P` sans modèle.** Un tel amer, dont le point est dans un `SILTNK_A` du maître, est classé « dans le réservoir du bâti collé (SILTNK_A) qui contient son point ».
   - C'est l'équivalent, établi par la géométrie, de `x3d_dans`, sans toucher au maître.
   - Rien n'est reconstitué : le volume reste celui du `SILTNK_A` du maître (HEIGHT et forme de cuve).
   - Un `SILTNK_P` hors de tout `SILTNK_A` reste en échec.

## Résultats (empreintes SHA-256 relevées avant toute passe)
| Zone | `generer` | Deux passes | `build/monde_3d/<zone>` par rapport à avant |
|---|---|---|---|
| le_havre | code 0 | mêmes octets | `bati.json` seul (motifs « hors des tuiles écrites ») |
| antifer | code 0 | mêmes octets | inchangé |
| port_2000 | code 0 | — | inchangé |

- Le Havre livre 9 fichiers de bâti au lieu de 28. Les 19 orphelins étaient hors de toute tuile de l'index et donc jamais chargés.
- `build/godot` : `generer --zone` le réécrit à chaque zone. Après la dernière passe (port_2000), il est aux mêmes octets qu'avant la tâche.
- `build/monde` : intact (1 318 fichiers, `manifeste.json` 42d638c7…).

## Chaîne du monde
Aucune n'est nécessaire du fait de cette tâche. `monde.py` n'est pas touché et le bâti de la pyramide passait déjà par sa propre fonction de tuile. `build/monde` est intact.

## Non vérifié
- Le Havre n'a pas été rejoué après le dernier déplacement de la règle « non posé ». Ses 14 objets concernés ne sont pas du balisage, donc ce déplacement ne change pas leur classement.
- Aucune vue ni lancement réel.
- Les cotes des 4 `SILTNK_P` d'Antifer (HEIGHT, ESTIME LiDAR) ne sont pas comparées au faîtage des `SILTNK_A` construits.
- La règle « generer --zone ne construit que dans l'emprise du MNT » n'est écrite que dans le code (docstrings de `placements` et commentaire de `decouper`), pas dans `docs/30_monde.md`.

## Références
Documents utilisés : `.claude/taches/monde_generer_antifer_havre.md` ; `.claude/taches/journal/monde_controle_bati.md` ; `docs/30_monde.md` § 7.5 et § 7.8 ; `outils/monde_3d/generer.py` (`decouper`, `placements`, `controler`, `controler_bati`) ; `outils/monde_3d/bati.py` (`construire`, motif « hors des tuiles écrites »).
Documents utiles : `docs/00_cadre.md` ; `docs/90_organisation.md` ; `outils/monde_3d/monde.py`.
