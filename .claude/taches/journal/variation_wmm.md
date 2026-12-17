<!-- ETDEL © 2026 — journal du chantier variation_wmm : variation magnétique du WMM2025 au compas -->
# Variation magnétique du WMM2025 au compas (chantier `variation_wmm`, 17/12/2026)

## Défaut
Le compas magnétique prenait sa déclinaison dans `[magnetisme]` du `zone.toml`. Seule la zone fictive `essai` en
déclare une ; sur le monde `manche` elle valait 0, et le cap compas était faux de la variation (≈ 1,4° au Havre).

## Chemin de la déclinaison (avant)
- `pytheas/commun/zone.py` : champ `magnetisme` (section `[magnetisme]`, vide sur `manche`).
- `pytheas/serveur/capteurs/compas.py` : `declinaison_zone(section, annee)`.
- `pytheas/serveur/scenario/exercice.py` : `charger_exercice` pose `monde.magnetisme[navire] = (declinaison, deviation)`
  au début de l'exercice ; `preparer_pnj` reprend la déclinaison du premier navire pour un PNJ ajouté en direct.
- Lecteurs : `Monde.mesures_pilote` (`monde.py`, pilote sur compas, `SOURCE_MAGNETIQUE`) et `flux.instantane_mesure`
  (mesures publiées, `capteurs.mesures.mesure_magnetique` : `cap`, `deviation`, `declinaison`) ; NMEA `HDG`
  (`commun/nmea.py`, champs variation E/W) ; instantané du monde (`monde.magnetisme`, copie).
- Phileas : compas `instrument_magnetique.gd` (champ `VAR`), lecteur NMEA `nmea.gd` (HDG), NAVIPILOT et onglet pilote
  (cap de la source `MAG`) : tous affichent la mesure du serveur. Aucun appareil ne calcule ni n'invente une variation :
  Phileas n'est pas touché. RMC laisse son champ variation vide (comme avant).

## Ce qui est fait
- `pytheas/commun/geo.py` : `champ_wmm(lat, lon, altitude, annee)` (X, Y, Z en nT) et `declinaison_wmm(lat, lon, annee)`
  (degrés, > 0 Est, au niveau de l'ellipsoïde), fonctions pures, calcul du rapport WMM2025 § 1.2 (géodésique →
  géocentrique sur WGS84, coefficients à la date, Legendre semi-normalisées de Schmidt au degré 12, rotation vers le
  repère géodésique, D = atan2(Y, X)). Aucune dépendance ajoutée.
- `pytheas/commun/wmm2025.py` : le fichier officiel WMM.COF copié tel quel (sha256 dfa85978…582f cité en tête), source,
  date et domaine public cités. Module Python plutôt que fichier de données : PyInstaller l'embarque sans toucher la
  construction.
- `pytheas/serveur/scenario/exercice.py` : `VariationZone(plan, annee)`, posée dans `monde.variation` seulement pour une
  zone **sans** `[magnetisme]` ; année = `annee_decimale(debut)` ; position non finie : NaN, propagé au cap comme
  avant (pas d'exception dans le thread physique). Hors 2025,0–2030,0 : extrapolation linéaire du modèle
  (variation séculaire) et message au journal du serveur au chargement (pas pour un aperçu), pas d'arrêt.
- `Monde.mesures_pilote` et `flux.instantane_mesure` prennent `monde.variation(n, e)` quand elle est posée ; sinon la
  déclinaison de `magnetisme`, comme avant. `monde.magnetisme`, l'instantané, le protocole et les formats de fichier ne
  changent pas.
- Registre des sources : ligne `noaa_wmm2025` (`Pytheas/monde_production/sources/registre.csv`) ; fichiers rangés dans
  `_SAUVEGARDE_SOURCES_SIMU\sources_monde\telechargements\noaa_wmm2025` (WMM2025COF.zip, WMM2025_TEST_VALUES.txt et
  .pdf, WMM_Report_2025.pdf), téléchargés par curl, sans compte.
- Consignes : `docs/20_instruments.md` § 6.2 (compas) et À faire 0.28.0, questions 65 et 66 ; `docs/30_monde.md`
  § 7.3.2, contrat du monde (`magnetisme/` non livré), § 7.12.2, point 3 de l'À faire 0.28.0 retiré (fait) ;
  `CHANGELOG.md` (En cours) ; commentaires périmés de `zone.py`, `compas.py`, `monde.py`.

## Choix : nœud de 1 km plutôt que recalcul après une distance parcourue
Un recalcul « quand le navire s'est déplacé de X m » demande de garder la dernière position de calcul : un état caché,
qui dépend du chemin suivi et casse le rejeu depuis un instantané. Un calcul à chaque appel coûte ≈ 82 µs (WMM 71 µs,
projection inverse 11 µs) par navire, au pilote à chaque pas et à chaque publication des mesures. Retenu : la variation
au nœud le plus proche d'une grille de 1 km du plan de calcul (`round(n/1000)`, `round(e/1000)`), mise en cache
(`functools.lru_cache`, 4 096 nœuds) : fonction de la seule position, donc rejeu au bit près, cache sans effet sur la
valeur. Gradient de la variation sur la Manche au plus 0,0051 °/km (Brest à Dunkerque, 17/12/2026) : écart au point
au plus 0,004°, saut au passage d'un nœud au plus 0,005°, loin sous le dixième de degré affiché.

## Preuves
- **Valeurs d'essai officielles** : les 12 points de `WMM2025_TEST_VALUES.txt` (page NCEI, 02/2025 ; X, Y, Z au dixième
  de nT, D au centième) et les 100 points de `WMM2025_TestValues.txt` (archive WMM2025COF.zip ; X, Y, Z au millionième)
  passent : écart au plus 0,0007 nT sur X, Y, Z, 0,005° sur D (D publié arrondi au centième). Test :
  `tests/capteurs/test_variation_wmm.py` (les 12 de la page, 14 de l'archive).
- **Le Havre et Douvres, 17/12/2026 à 12 h UTC** (année 2026,960) : Le Havre 49°29,0′ N 000°06,0′ E : **+1,43° E** ;
  Douvres 51°07,0′ N 001°20,0′ E : **+1,73° E** (Brest +0,07°, Cherbourg +0,89°, Dunkerque +2,05° ; dérive au Havre
  +0,16 °/an). Calculateur de la NOAA **non lu** : la page et son API demandent une inscription (clé). Service web du
  British Geological Survey (coproducteur du WMM), lu sans compte le 17/12/2026, date 2026-12-17 (0 h), altitude 0 :
  Le Havre 1,433° E (X 20 637, Y 516, Z 43 950 nT), Douvres 1,727° E (19 717, 594, 44 950 nT) ; le module donne les
  mêmes valeurs au millième de degré et au nT (test `test_le_havre_et_douvres_comme_le_calculateur_du_bgs`).
- **Compas sur `manche`** (`manche_ferry_215_maquette`) : déclinaison mesurée = WMM au point à 0,004° près, > 1° E ;
  cap compas = cap vrai − variation − déviation (déviation non nulle du ferry), même cap au pilote sur compas.
- **Zone `essai`** : 1 500 pas du `essai_ferry_215_petits_fonds`, pilote engagé en mode cap sur le compas (mode et
  source relus à la fin : `cap`, `magnetique`), mesures et états à chaque pas : empreinte sha256 identique sur `main` et
  sur le chantier (c67d1ddc…baf). `monde.variation` reste None. `main` n'a servi que de référence en lecture (aucun
  fichier touché, `git status` propre).
- **Rejeu** : deux passages du chantier sur `manche` (1 500 pas, pilote engagé sur le compas, processus neufs, cache
  froid) donnent la même empreinte (c1d8edca…594b), différente de celle de `main` (57550ef1…dfe) : la variation agit.
- **Coût** : appel en cache 0,42 µs, un par navire au pilote sur compas à chaque pas et un par navire publié à chaque
  mesure ; ≈ 80 µs une fois par nœud de 1 km franchi. Pas et mesures sur `manche` : mêmes temps que `main` au bruit près
  (pilote engagé : 1,21 ms le pas sur `main`, 1,21 à 1,23 ms sur le chantier ; mesures 2,67 à 2,69 ms sur les deux).
- **Banc KVLCC2** (`--navire kvlcc2 --rapport`, `main` puis chantier) : rapports identiques hors la ligne du coût d'un
  pas (258,8 µs contre 258,9 µs). Attendu par construction : le banc ne lit pas la déclinaison.
- **Suite rapide** (`-m "not lent" -rs`, 17/12/2026, sur `fa1b88f`, après la fusion de `main`) : 2804 passés, 1 sauté (`tests/noyau/test_monde_carte_radar.py:54`, zone `essai_monde` absente), 168 désélectionnés (lents), 4 xfail (écarts connus en xfail strict : critères du banc, roulis du KVLCC2, feux de mouillage du ferry de 215 m), aucun échec, 614 s. Code importé : `chantiers\variation_wmm\Pytheas\pytheas` (vérifié aussi dans un sous-processus, `PYTHONPATH` sur le Pytheas du chantier).

## Non vérifié, points ouverts
- Rejeu d'une session `manche` enregistrée avant ce changement : la version reste 0.29.0, `rejouer.version_avant` ne peut
  pas la distinguer ; elle se rejoue avec la variation (cap compas différent ; trajectoire différente si le pilote était
  sur le compas). Une clé de `session.json` pour la distinguer serait un changement de format : non faite, à décider.
- Date de l'exercice changée à chaud : la variation reste celle du début (question 66 du document 20).
- Hors validité du WMM2025 : question 65 du document 20 (défaut : extrapolation et message).
- Aucun essai en cabine (lecture du `VAR` et de HDG dans OpenCPN) : non fait.

## Références
### Documents utilisés
- Chulliat A., Brown W., Nair M., Gomez Perez N., Young L.-Y., Watson C., Boneh N., Beggan C., Meyer B., Paniccia M.
  (2025), *The US/UK World Magnetic Model for 2025-2030: Technical Report*, NOAA NCEI, doi:10.25923/prbc-s316,
  https://library.oarcloud.noaa.gov/noaa_documents.lib/NESDIS/NCEI/WWM_Report_2025.pdf (§ 1.2, § 1.3).
- NOAA NCEI, coefficients WMM2025 (WMM.COF, archive WMM2025COF.zip du 17/12/2024),
  https://www.ncei.noaa.gov/sites/default/files/2024-12/WMM2025COF.zip.
- NOAA NCEI, valeurs d'essai WMM2025, https://www.ncei.noaa.gov/sites/default/files/2025-02/WMM2025_TEST_VALUES.txt et
  https://www.ncei.noaa.gov/sites/default/files/2025-02/WMM2025testvalues.pdf.
- NOAA NCEI, page du modèle (validité, domaine public), https://www.ncei.noaa.gov/products/world-magnetic-model.
- `docs/00_cadre.md` § 4.7 et § 4.8 ; `docs/20_instruments.md` § 6.2 ; `docs/30_monde.md` § 7.3.2 et § 7.12.2.
### Documents utiles
- British Geological Survey, service web du WMM2025, https://geomag.bgs.ac.uk/web_service/GMModels/wmm/2025/ (lu le 17/12/2026).
- NOAA NCEI, calculateur en ligne (inscription demandée, non lu), https://www.ngdc.noaa.gov/geomag/calculators/magcalc.shtml.
- Langel R. A. (1987), « The main field », in *Geomagnetism*, vol. 1, Academic Press (fonctions de Schmidt).
