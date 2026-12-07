<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_r1 (agent monde_s57) -->
# Seine aval : remède R1 (derives.py de 00eae00) rejoué sur copie jetable (27/11/2026)
Copie de référence `chantiers\seine_aval` (eecb23f) non touchée. Copie jetable : scratchpad `seine_aval_r1\` (outils, config, banque, maitres\seine_aval, `derives.py` de 00eae00). Chaîne `derives`, `exporteur`, `releve_carte --cellule` passée sans erreur.

**Deux écarts à la consigne, faits dans la copie jetable seulement**
- `gabarit.py` de 00eae00 repris aussi : `derives.py` de 00eae00 appelle `gabarit.date_fixe`, absent d'eecb23f (ajout pur, date fixe des GeoPackage). Les autres fichiers (`fonds`, `squelette`) restent ceux d'eecb23f, donc `chantier/3D` doit porter `gabarit.date_fixe` avec `derives.py`.
- `outils/chemins.py` : `SOURCES` pointé en dur sur `_SIMU\Monde\sources` (la copie n'est pas sous `_SIMU`). Le `mnt_maitre.tif` et `maitre.gpkg` sont ceux de la copie de référence (`fonds` non rejoué).

**2. Contrôle des estrans : vert.** « ok : aucun estran de la cellule hors de l'estran du plan » (avant : 5 morceaux). Les contrôles de `derives` passent aussi (carte jamais plus profonde que le MNT en 156 083 centres, 26 sondes) ; l'exporteur et le raccord bande 4 / bande 5 passent (carte jamais plus profonde que le MNT en 156 026 points).

**3. Isobathe 0 de la cellule face à la carte (seule isobathe mesurée : bornes de la fiche)**
- Cellule → carte : médiane 1,2 m, 95 % sous 6,5 m, maximal 13,0 m ; carte → cellule : médiane 1,2 m, 95 % sous 6,3 m, maximal 11,7 m. Avant : 95 % à 7,1 m (cellule → carte). Critère de 6 m toujours non tenu (6,5 m).
- 55 points sur 647 au-delà de 6 m : 46 côté sûr (estran de la cellule plus grand), 9 côté non sûr, en 2 amas : 6 points vers (633 524 / 472 011), jusqu'à 8,7 m, et 3 vers (633 410 / 472 026), jusqu'à 6,4 m. L'amas non sûr est le même que dans le journal estrans (8 points, il y en a un de plus, à 6,0x m : seuil et pas d'échantillonnage inchangés, écart non expliqué).
- Estran par secteur : radicatel 42,84 ha (relevé 42,64), quillebeuf 3,95 ha (3,64), port_jerome 0,14 ha (relevé 0,00 ; écart d'isobathe 1 502 m : anneau de la cale 0132, excusée, comme prévu).

**4. Cellule XX5RADPJ.000 face à celle de la copie de référence**
- DEPARE 35 → 30, DEPCNT 31 → 26 ; COALNE, DRGARE, LNDARE, M_*, SLCONS, SOUNDG inchangés (nombres, surfaces, longueurs). 221 701 → 217 080 octets.
- Union des DEPARE identique (2 520 504 m², différence symétrique 0). Seul change le partage estran / 0 à 2 m : estran (DRVAL1 < 0) de 7 à 3 faces, 47,34 → 46,92 ha, soit 4 147 m² rendus à la zone de 0 m (13 → 12 faces, 66,59 → 67,01 ha) ; aucun m² d'estran ajouté. Zones de 2 m et de 5 m inchangées.

**Non vérifié** : `fonds` rejoué avec 00eae00 (non nécessaire à R1 : `derives` ne lit que son résultat) ; autres zones et bases ; exporteur de la copie de référence rejoué pour comparaison octet à octet (la comparaison se fait sur la cellule déposée dans son `build\enc`, datée du 26/11 18:46).

## Références
**Documents utilisés** : `.claude/taches/monde_seine_aval_r1.md` ; journal `monde_seine_aval_estrans.md` ; commit 00eae00 (`derives.py`, `gabarit.py`) ; `outils/monde_s57/releve_carte.py` (`poser`) ; `build/enc/ENC_ROOT/XX5RADPJ.000` de la copie de référence.
**Documents utiles** : `docs/30_monde.md` (§ 7, isobathes et estran) ; `.claude/agents/monde_s57.md`.
