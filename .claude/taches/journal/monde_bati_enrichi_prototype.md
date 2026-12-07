<!-- ETDEL © 2026 — compte rendu de la tâche monde_bati_enrichi_prototype (agent monde_3d) -->
# Bâti enrichi vu de l'eau : prototype (18/11/2026)
Copie `chantiers\3D` (7673266). Rien n'a été écrit dans `build/`, `banque/` ni les fiches ; aucun commit. Fichiers : `outils/monde_3d/bati_enrichi.py` et `bati_enrichi_blender.py` (neufs), `bati.py` et `monde.py` (modifiés).

**Méthode.** C'est une étape de `bati.construire(..., enrichir=None)`, désactivée par défaut et activée par `monde.py --bati-enrichi`. Elle touche les bâtiments à moins de 300 m de l'eau navigable (MNT maître dans le contour, plus de 2 m sous le ZH). Emprise, égout et faîtage restent ceux du maître : la carte commande.
- Toit : le MNS LiDAR HD à 1 m ([relief] des fiches, cote NM = IGN69 − 0,585) choisit la forme par l'écart quadratique moyen (EQM) sur les mailles à plus de 1 m des murs. Formes essayées : celle de `bati.py`, k travées à deux pans (1 à largeur/6 m, sur chacun des deux axes), paliers lus à l'histogramme, cône des réservoirs. Une autre forme n'est retenue que si elle baisse l'EQM de 25 %.
- Façades : rez-de-chaussée dessiné à part (vitrine, porte, ou porte de quai sur 5 m pour les hangars), corniche des styles maçonnés, débord de 0,4 m, acrotère s'il est mesuré. Toutes ces valeurs sont `# ESTIME` avec leur méthode ; un seul matériau ajouté par tuile, `rdc_<style>`.

**Identité** (`--identite`). Le bâti des deux maîtres (16 209 bâtiments, 29 .glb, 20 397 328 octets) sort au même octet et au même registre avec le `bati.py` du commit et celui d'aujourd'hui sans l'étape (SHA-256 f84d157dae54). Cela prouve la fonction ; le monde n'a pas été rejoué.

**Échantillon** (23 bâtiments, `ECHANTILLON`, pris dans la carte de l'étude) : 5 de la reconstruction, 2 de béton, 4 de brique, de pierre ou d'agglomérés, 1 maison, 4 hangars des bassins, 2 entrepôts, 3 équipements, 2 réservoirs de la CIM.

**Planches** (`captures\monde_bati_enrichi\NN_<id>.png`). Avant et après ; œil à 10 et 25 m NM, à 100 et 300 m de la façade, du côté de l'eau ; rendu Blender sans fenêtre, 40° de champ vertical sur 1920 × 1080, recadré aux pixels de l'écran.
- Se voit : le rez-de-chaussée, net à 100 m et lisible à 300 m ; les paliers (07 : volume haut dans l'angle, non au centre) ; le cône des réservoirs, depuis 25 m.
- À peine visible : la corniche, un trait à 100 m, absente à 300 m ; les travées, seulement depuis 25 m sur le bâti bas.
- Invisible depuis l'eau : l'acrotère.

**Formes** (2 254 bâtiments à moins de 300 m de l'eau, dont 1 028 des 1 031 vus par l'étude).
- 1 927 bâtiments changent ; 327 restent identiques (`leger`, réservoirs plats).
- 158 toits changent de forme : 83 en travées, 49 en paliers, 26 en cônes.
- 658 gardent le toit de `bati.py` faute de MNS : 620 ont moins de 12 mailles, 38 sont hors des dalles.
- 10 acrotères sont retenus, dont 2 sur des réservoirs.

**Coûts** (Godot 4.7.2 sans fenêtre, `GLTFDocument`, images écartées comme dans l'étude) :
- Échantillon en un .glb : 745 → 1 432 triangles, 62 → 122 ko, 11 → 17 primitives, lecture 1,3 → 1,8 ms.
- Bâti des deux maîtres en tuiles de 1 km : 275 495 → 308 370 triangles, 20,4 → 23,0 Mo, 260 → 319 appels de dessin, lecture 395 → 429 ms. Médiane par bâtiment : 18 → 26 triangles.
- Aux 1 031 vus, au prorata : environ +15 000 triangles, +1,2 Mo et +16 ms (l'étude estimait +122 500 triangles).

**Contrat proposé (non codé)** : un seul `bati_<z>_<x>_<y>.glb` par tuile, en trois nœuds.
- « corps » : le bâti non enrichi. « detail » : la version enrichie des bâtiments de la bande. « simple » : la version d'aujourd'hui de ces mêmes bâtiments, seuls dédoublés (environ +0,6 Mo).
- Phileas règle `visibility_range` : « detail » de 0 à environ 1,5 km (ESTIME), « simple » au-delà.
- Pourquoi c'est mieux que le défaut de la question 36 : index (format 2), anneaux et chargeur inchangés ; le surcoût de tout charger à 10 km est mesuré et faible. Un niveau N1 (300 m à 1 km) est la même étape avec une autre distance.
- Ce qui change dans Monde : `bati.glb` écrit plusieurs nœuds ; `lire_glb` et les contrôles du bâti les lisent ; tolérance pour le débord (0,4 m) et la corniche (0,3 m) hors de l'emprise ; registre `plages` étendu.
- Ce qui change dans Phileas (`decor_tuiles._remarquable`, lu) : seulement les distances selon le nom du nœud ; `rdc_*` passe déjà (images rangées par matériau). Le contrat (§ 7.5.3, § 7.8.4) est à écrire par l'agent principal.

**Douteux.**
- Les toits de la BD TOPO sont 0,5 à 1,4 m au-dessus du cœur du MNS sur les toits plats, égout compris : l'acrotère ne se mesure pas au pas de 1 m.
- LHV-2536, classé terrasse, reçoit deux pans de 1,6 m.
- La maison 12 reçoit la vitrine commerciale de la reconstruction.
- Les paliers tirés des mailles laissent de petits triangles au contour (15).
- Îlots Perret et Hangar 42 : EQM de 2 à 6 m (cours, ailes basses).
- PDM-16034 n'apparaît pas au LiDAR.
- Planches : sans voisins, sol plat, l'œil à 300 m peut tomber à terre.
- Non vérifiés : `monde.py --bati-enrichi` de bout en bout (`build/` interdit ; `--controle` y serait rouge par construction) ; les octets de deux passes enrichies.
- Un autre agent modifie `outils/monde_s57/` dans la même copie : je n'y ai pas touché.

**Références.**
- Utilisés : `docs/30_monde.md` § 7.5.3, 7.8.1, 7.8.4, 7.9.3, question 36 ; journal `monde_front_de_mer_etude.md` ; `bati.py`, `banque_bati.py`, `monde.py`, `generer.py`, `squelette.py` ; fiches `le_havre`, `port_2000` ; Phileas `decor_tuiles.gd`, `postes_vue.gd` ; IGN LiDAR HD, BD TOPO (Licence Ouverte 2.0).
- Utiles : Godot 4.7, `GeometryInstance3D.visibility_range_*` ; glTF 2.0.
