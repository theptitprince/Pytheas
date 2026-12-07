<!-- ETDEL © 2026 — compte rendu : quai, voie C, lecture étroite codée dans fonds.py (agent monde_s57) -->
# Quai, voie C, lecture étroite : compte rendu
**Changement** (`chantier/quai_c`, 4b3f06c). Le code est dans `outils/monde_s57/fonds.py` :
- `devant_quais` (l. 337) ;
- `SONDE` (l. 107) ;
- `Milieux.solide_quais` (l. 271) ;
- appel dans `main` (l. 877), après les fonds dragués et avant l'écriture ;
- la règle est ajoutée à l'en-tête (l. 32).

Les nœuds changés prennent l'origine OUVRAGE (l. 878) : le contrôle « terre sans cote jamais sous la PM95 » ne les compte plus. Un nœud lu à terre est un nœud qui n'est pas sous la PM95, en simple précision : un nœud ramené à exactement 3,15 est sec pour la grille. Il fallait cette lecture pour retrouver l'étude, qui comptait en float64. En float32 strict, on n'avait que 16 nœuds au lieu de 18 au Havre, et 14 au lieu de 31 à Port 2000.

**Essai.** `python -m outils.monde_s57.essai_quai_c` passe (ok) :
- le nœud devant la face passe au pied, y compris un nœud à la PM95 ;
- le nœud derrière la face, dans le carré coupé, ne bouge pas ;
- sans face, rien ne change.

**Maîtres** (`python -m outils.monde_s57.fonds <zone>`, deux passes). Chaque passe sort aux mêmes octets, et tous les contrôles `ok` passent, squelette et gel 1 compris :

| maître | nœuds changés | étude | MNT identique à celui de l'étude (c) |
|---|---|---|---|
| le_havre | 18 | 18 | oui |
| port_2000 | 31 | 31 | oui |
| havre_bassins | 77 | 77 | oui |
| seine_estuaire | 9 | 9 | oui |
| antifer | 0 | 0 | oui |

- **Preuve des octets.** Antifer sort avec un sha256 `260b224d73084699…`, le même que celui de `9896e34:maitres/antifer/mnt_maitre.tif`.
- **Avant la règle.** Le code d'avant la règle redonnait déjà antifer aux mêmes octets.
- **Le reste du maître.** Aucun `maitre.gpkg` n'a changé.
- **Base.** Les maîtres `base*` n'ont aucune face hors TALUS, et `fonds.main` ne les produit pas.

**Dérivés du Havre**, comparés à `fusion_seine\build\derives\le_havre\` par lecture des couches (`creux\derives_sim.py`). Les résultats sont les mêmes au 1:12 000 et au 1:45 000 :
- **DEPARE** : 3 surfaces redécoupées (3 retirées, 3 nouvelles, soit 6 au compte de l'étude) ;
- **DEPCNT** : 3 lignes redécoupées (6 au compte de l'étude) ;
- **DRVAL1** : plus grand écart 0,00 m ;
- **SOUNDG** : aucune sonde changée ;
- aucun arrêt « carte plus profonde que le MNT ».

**Texte de la règle** (pour `docs/30_monde.md`) :
> Face de quai, lecture étroite : dans chaque carré de quatre nœuds de 5 m coupé par une face (SLCONS_L hors talus), les nœuds lus à terre (pas sous la PM95) du côté eau de la face passent à la cote du pied ; ceux de derrière restent à terre, toutes zones. Côté eau : celui où la terre du maître (LNDARE_A, SLCONS_A) ne revient pas à 20 m du milieu du segment (ESTIME, deux fois PIED). Cote du pied : la plus profonde des mailles d'eau voisines, huit voisines, sinon couronne de 5 × 5 (ESTIME).

**Non vérifié.**
- **Segments indécis.** Quand la terre est des deux côtés de la face, ou d'aucun, le segment est ignoré. C'est le cas de :
  - 46 segments sur 186 au Havre ;
  - 63 sur 371 à Port 2000 ;
  - 55 sur 1 534 dans les bassins du Havre ;
  - 133 sur 153 dans l'estuaire de la Seine ;
  - 4 sur 4 à Antifer.

  Ces faces restent sans lecture étroite : à regarder.
- Dérivés de port_2000, havre_bassins et seine_estuaire non repassés.
- Cellules, tuiles 3D et `monde.py` non touchés (autre agent).
- Aucun rendu.

## Segments au côté eau indécis, par CATSLC (mesure, rien codé)
Quais du serveur (`_CATSLC_QUAIS` 6, 15, 16 de `pytheas/commun/zone.py`) / digues, môles, jetées en eau des deux côtés (CATSLC 3, 4, 5, 7) / reste (tous CATSLC nul, mur droit) : le_havre 16 / 6 (jetée 4) / 24 ; port_2000 10 / 0 / 53 ; havre_bassins 0 / 0 / 55 ; seine_estuaire 1 / 132 (digues de guidage 7) / 0 ; antifer 0 / 4 (jetée 4) / 0. Tous les quais ignorés sont de CATSLC 6 (« 2× » : terre des deux côtés ; « 0 » : d'aucun côté ; milieux du segment, WGS84) :
- LHV-SLCONS-0006 49.49161 N 0.09429 E 2× ; -0010 49.48647 0.11194 0 ; -0013 49.48403 0.10330 2×, 49.48393 0.10198 0, 49.48391 0.10171 0, 49.48396 0.10171 0 ; -0019 49.48084 0.10542 0, 49.48115 0.10571 0
- LHV-SLCONS-0020 49.48247 0.11278 2×, 49.48258 0.11281 0, 49.48275 0.11279 0, 49.48281 0.11280 0 ; -0023 49.48633 0.11469 2×, 49.48653 0.11458 2×, 49.48666 0.11432 2×, 49.48671 0.11379 2×
- PDM-SLCONS-0068 49.48282 0.11693 2× ; -0069 49.48312 0.11693 2× ; -0075 49.47562 0.16179 0 ; -0084 49.48708 0.12179 2×, 49.48693 0.12172 2× ; -0087 49.48906 0.12324 0 ; -0090 49.48493 0.12380 0, 49.48505 0.12398 0 ; -0091 49.48522 0.12396 2× ; -0092 49.48580 0.12438 0
- SES-SLCONS-0020 49.42806 N 0.24804 E 2×

## Références
Utilisés : `.claude/taches/monde_quai_c_code.md` ; `journal/monde_quai_c_creux.md` (lecture c, scripts `creux\lectures.py`, `derives_sim.py`) ; `outils/monde_s57/fonds.py` ; `outils/monde_socle/essai_chenaux.py`. Utiles : `docs/30_monde.md` § 7.5 et § 7.8.1 ; `docs/00_cadre.md` § 4.7.

## Côté eau du serveur et garde (5540bc0, 28/11/2026, 22 h 20 ; terminé)
- **Changement** (`outils/monde_s57/fonds.py`) : `EPAISSEUR_TEST` 0,25 m remplace `SONDE` (l. 110) ; côté eau à ±0,25 m du milieu, puis vote au pas, puis vote de la ligne, écrit d'après `contact.py:405-426` (non importé : en ligne dans `obstacles_zone`) (l. 356-362) ; segment d'un nœud : le plus proche où il se projette, t dans [0, 1] (l. 380-394) ; garde : nœud à plus de 2,5 m dans LNDARE_A ∪ SLCONS_A laissé à terre et listé (l. 395-403), puis `ok` de contrôle (l. 412).
- **Pourquoi la garde filtre** : en assertion seule, le_havre s'arrêtait sur 5 nœuds : segments enfouis dans la terre qui prennent le vote de leur ligne (LHV-SLCONS-0006, 0007), terre posée devant le bout d'une face (0028). L'`ok` ne peut donc plus tomber ; la preuve est le contrôle indépendant ci-dessous.
- **Essai** `essai_quai_c` ok : cas d'avant, plate-forme 12 m, darse 15 m (le nœud lu à terre devant la face passe), coin rentrant, coin saillant, segment enfoui, terre devant le bout d'une face, faces en pleine eau. Le code d'avant échoue à la darse ; sans garde, le segment enfoui échoue.
- **Nœuds changés** (deux passes aux mêmes octets, tous les contrôles `ok`) : le_havre 12 (18 avant, 2 en commun) ; port_2000 17 (31, 17) ; havre_bassins 0 (77, 0) ; seine_estuaire 4 (9, 4) ; antifer 0 (0). Les 77 de havre_bassins étaient tous dans la terre (HBF-SLCONS-0039 : 60).
- **Mêmes octets que 9896e34** : antifer `260b224d…` et havre_bassins `e96ba19c…`.
- **Faces qui ne sont plus traitées** : LHV-SLCONS-0006, 0009, 0010, 0011, 0020, 0023, 0024, 0050, 0053 ; PDM-SLCONS-0001, 0002, 0014, 0016, 0020, 0068, 0069, 0090, 0110 ; SES-SLCONS-0018, 0019, 0020 ; les 7 faces HBF.
  - Parmi les nœuds perdus, 9 étaient dans l'eau du maître : LHV-0053, 0024, 0020, PDM-0110, 0069, 0068, 0020 (2). Ils sont tous au-delà du bout d'un segment (t de −0,48 à 1,21), donc exclus par la règle.
  - Les autres nœuds perdus étaient dans la terre.
  - Faces nouvelles : LHV-SLCONS-0014 (6 nœuds), 0028 (3).
- **Contrôle Cotes** (`compter.py`) : 0 nœud abaissé à plus de 2,5 m dans une emprise cotée, aux cinq maîtres ; au Havre, 7 nœuds à 0,58 m au plus du bord. Ce compte est circulaire, puisque `compter.py` appelle `devant_quais`. Contrôle indépendant sur le MNT écrit : 0 nœud à plus de 2,5 m dans une emprise cotée et plus bas que sa cote, aux cinq maîtres.
- **Les 27 quais du serveur** ignorés avant : il n'en reste aucun d'ignoré.
  - le_havre : 13 décidés à 0,25 m, 3 au vote de la ligne (LHV-SLCONS-0006, 0023 ×2 : les plus fragiles) ;
  - port_2000 : 10 décidés à 0,25 m ;
  - seine_estuaire : 1 décidé à 0,25 m.
  - Au total, il reste 5 segments indécis sur 186 au Havre, 0 sur 371 à Port 2000, 0 sur 1 534 dans les bassins, 133 sur 153 dans l'estuaire (digues de guidage en eau des deux côtés), 4 sur 4 à Antifer.
- **Règle mise à jour** (pour `docs/30_monde.md`) :
  > Face de quai, lecture étroite : dans chaque carré de quatre nœuds de 5 m coupé par une face (SLCONS_L hors talus), les nœuds lus à terre (pas sous la PM95) qui se projettent dans un segment, du côté eau de celui-ci, passent à la cote du pied.
  > Côté eau : comme le serveur (contact.py), la terre du maître (LNDARE_A, SLCONS_A) à 0,25 m derrière le milieu du segment et pas devant ; sinon au pas de la grille ; sinon le vote de la ligne ; sinon la face est ignorée.
  > Garde : un nœud à plus d'une demi-maille (2,5 m) dans la terre du maître n'est jamais abaissé.
  > Cote du pied : la plus profonde des mailles d'eau voisines, huit voisines, sinon couronne de 5 × 5 (ESTIME).
- **Non vérifié.**
  - Dérivés, cellules et tuiles non repassés.
  - Aucun rendu.
  - Les nœuds au-delà du bout des faces, dans l'eau du maître, restent lus à terre : à regarder.
  - `qc/sonde.py` (brouillon) importe `SONDE`, retiré ; non corrigé, hors périmètre.
  - Rien à reprendre demain.

## Dérivés, cellules et contrôle carte/MNT du quai C (5540bc0), 29/11/2026 09 h 45 (monde_s57)
- Verdict : les contrôles passent sur les trois maîtres (derives : « carte jamais plus profonde que le MNT » ok aux deux bandes ; exporteur : tous ses contrôles ok, position maître-cellule 6,8 mm au plus). Aucune correction faite ; copie quai_c propre (rien à commiter, MNT remis tels que commités).
- Deux passes : derives (6 gpkg) et exporteur (7 cellules + catalogue) donnent les mêmes octets (sha256 identiques).
- Référence : le build de fusion_seine n'est pas à 9896e34 (réservoirs au MNS, portes, date d'édition du 28/11) ; vraie référence regénérée dans la copie avec les MNT de 9896e34 et le même code et les mêmes fiches.
- Objets changés, le_havre seul (derives.gpkg et derives_u4.gpkg) : 4 DEPARE (DRVAL1/DRVAL2 : -8,5/0 ; 0/2 ; 2/5 ; 5/10, ce dernier aire 1,39 km2) et 2 DEPCNT (VALDCO 0 et 5), tous par déplacement de sommets de 1 à 2 mm (écart de surface 0,000 à 0,006 m2). Plus grand écart de DRVAL1 : 0 (aucun DRVAL1 ni VALDCO changé). SOUNDG : aucune changée (144 et 12). port_2000 et seine_estuaire : dérivés identiques à l'octet.
- Cellules changées (sha256 avant -> après) : XX5LEHAV.000 47a4773d... -> f3d9b1b2... (870 242 octets, 29 octets diffèrent) ; XX4LHAPP.000 feabca85... -> b96183d6... (355 642 octets, 29 octets) ; CATALOG.031 (suite). Identiques : XX5P2000, XX4P2APP, XX5SESTU, XX4SEAPP.
