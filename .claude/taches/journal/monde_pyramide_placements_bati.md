<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_placements_bati (agent monde_3d) -->
# Placements et bâti du monde en pyramide (tâche 8, première moitié) — 17/11/2026

`chantiers\3D` (branche `chantier/3D`) : `outils/monde_3d/monde.py` (+ 280 lignes environ) et `bati.py` (+ 12, − 5) ; rien d'autre, aucun commit, aucun téléchargement. Écrit : `build/monde/remarquables/` (65 fichiers), clé `placements` de `build/monde/tuiles/index.json` ; les 4 tuiles éprouvées reconstruites aux mêmes octets.

## Ajouté à `monde.py`
- `tuile_du_bati(x, y)` : tuile écrite la plus fine (15, sinon 13) du centre d'un bâtiment, et son coin sud-ouest ; (None, None) hors tuiles.
- `placer(S, jumeaux=False)` : par maître `generer.placements` sur `generer.sol_zone` ; `dedoublonner` (même fonction que les ouvrages) sur les placements, puis sur les bâtiments ; fichiers livrés (grue mise à l'échelle par `banque_portuaire`, même nom de deux maîtres = mêmes octets sinon arrêt) ; un seul `bati.construire` pour tous les maîtres. `jumeaux=True` : bâti sans écart de doublon, pour le contrôle seulement.
- `livrer(zones)` : refait `remarquables/` en entier (rapide : tout se refait à chaque lancement, `--tuile` compris), rend les placements triés par identifiant. `indexer(..., placements)` écrit la clé.
- `bilan_placements`, `sommets`, `primitives`, `controler_placements` (contrôles), `empreintes` étendu à `remarquables/`.
- Identifiant du bâti collé : `bati_<z>_<x>_<y>`, au coin sud-ouest, cap 0, cote 0, « absolue », sans collision, `anneau` « moyen » ; grues « moyen » ; objets à `x3d_modele` « toujours ».

## `bati.py` (octets identiques prouvés)
`construire` : `cote` peut être une fonction `(x, y) → (clé de tuile, coin sud-ouest)` (clé `None` : bâtiment non construit, motif « hors des tuiles écrites ») ; `sol` peut être `{id_monde: fonction}` (le sol du maître de chaque bâtiment) ; la clé de tuile et le coin remplacent `i, j` (6 lignes). Appel d'avant (`cote` entier, `sol` fonction) inchangé.
Preuve : `bati.construire` sur `le_havre` et `port_2000` (placements de `generer`, `cote = 1000`) avant et après : SHA-256 des 9 et 29 `.glb` et du registre identiques (scratchpad `preuve_bati.py`, `bati_avant.json` = `bati_apres.json`). `generer` non lancé.

## Contrôles, sortie réelle (4 tuiles, 2 min 13 s avec les contrôles ; placements et bâti du monde entier : 31 s)
```
controle : deux passes, memes SHA-256 sur 74 fichiers   (terrain, ouvrages, index, remarquables/)
controle : 67 placements une fois, fichiers presents et eux seuls ; 28 remarquables et grues de Le Havre et Port 2000 de l'ancien decoupage retrouves (doublons ecartes : ['LHV-LNDMRK-0002', 'LHV-SILTNK-0001', 'PDM-LNDMRK-0007', 'PDM-LNDMRK-0008']), position au mm (ecart max 0.00e+00 m), cap et cote (ecart max 0.00e+00), drapeaux, octets des fichiers ; aucun de plus
controle : 14505 batiments construits une fois, plages des registres = primitives des 43 .glb, images des murs presentes ; Le Havre et Port 2000 : bati sans ecart de jumeaux (21897 batiments, 903265 sommets) egal a l'ancien (908053 sommets) au mm dans les deux sens, sauf 4748 sommets anciens de batiments couverts par un remarquable de l'autre maitre ; bati livre (14505 batiments) inclus dans l'ancien, les 7392 jumeaux ecartes et les couverts expliquent les 77222 sommets anciens restants
```
(les contrôles d'avant, terrain, ouvrages, index, bords communs, passent tels quels.)

## Comptes
- Placements : 67 (`toujours` 22, `moyen` 45 dont 43 de bâti collé, 2 grues). Remarquables et grues : 24 ; ceux de `seine_estuaire` : aucun, ni bâtiment.
- Bâti, Le Havre : 7 249 construits ; non construits : 94 couverts par un remarquable, 1 015 sous 5 m² ; Port 2000 : 7 256 construits ; 24 couverts, 578 sous 5 m². Aucun hors des tuiles écrites. Doublons écartés : 167 de Le Havre, 8 332 de Port 2000 (placements compris : les 4 ci-dessus).
- `remarquables/` : 65 fichiers, 21 583 636 octets, dont 43 `bati_*` (le reste : modèles de la banque).
- Durées : la construction Blender du monde entier est inchangée : `python -m outils.monde_3d.monde` ≈ 10 min ; avec `--controle` ≈ 25 min + 2 min (deux passes et bâti sans jumeaux de plus). Commande, depuis `chantiers\3D` : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe -m outils.monde_3d.monde [--controle]`.

## Découvertes et choix
- **Le Havre et Port 2000 se recouvrent pour le bâti** : 8 499 doublons (même bâtiment des deux maîtres à moins de 5 cm, sol propre à chacun : bas des murs différent). L'ancien découpage les construisait deux fois ; l'ancien « aucun doublon d'ouvrage » ne vaut donc pas pour le bâti. Gardé : le maître dont le contour contient l'objet, sinon le plus ancien (règle des ouvrages).
- **Couverture par remarquable entre maîtres** : les remarquables de tous les maîtres servent à écarter un bâtiment couvert (88 de Port 2000 couverts par ceux de Le Havre, construits en double avant). Contrôle écrit en conséquence (sommets anciens sans neuf = jumeaux écartés ou couverts, vérifiés).
- Contrôle du bâti : égalité au mm sur le bâti sans doublon écarté (preuve de la construction), puis inclusion du bâti livré et explication de ce qui manque ; une égalité directe du livré à l'ancien est impossible par construction.
- Tolérance : 1 mm, comme les ouvrages (float32 des `.glb`).

## Douteux ou non vérifié
- Pieds du bâti du 13 : le sol vient du MNT de 5 m du maître (`sol_zone`), pas du terrain de 10 m du 13 : jours ou enfoncement possibles, non contrôlés, comme pour les ouvrages.
- Un jumeau écarté peut avoir un sol de l'autre maître : le bas des murs peut différer de quelques décimètres de l'ancien ; non regardé à l'œil.
- Règle de clé (SHOM, BD TOPO) des doublons : les paires trouvées le sont toutes par distance (Hausdorff < 5 cm), non par clé.
- Tuiles de 13 ou de 9 au-delà de la Seine, tuile hors de la fiche : bâtiment « hors tuiles écrites » listé, aucun cas ici.
- Seul le monde éprouvé sur 4 tuiles pour la partie Blender ; `placer` est, lui, toujours sur le monde entier.

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_placements_bati.md`, `.claude/agents/monde_3d.md`, `CLAUDE.md`, `.claude/taches/journal/monde_pyramide_contrat.md` (points 1, 2, 6), `.claude/taches/journal/monde_pyramide_tuiles_3d.md`.
- `docs/30_monde.md` § 7.3.3, 7.5, 7.8.1 (étapes 7 et 8), 7.8.4, 7.10.1, 7.12.1.
- Monde : `generer.py` (`decouper`, `placements`, `sol_zone`), `bati.py`, `monde.py`, `pyramide.py` ; Pytheas `monde/le_havre` et `monde/port_2000` (lecture).
### Documents utiles
- Khronos, glTF 2.0 (accesseurs, float32).
