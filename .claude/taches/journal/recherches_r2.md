<!-- ETDEL © 2026 — journal R2 : feux d'écluse en cabine, chiffrage (recherche, rien de codé) -->
# R2 — Feux d'écluse en cabine, chiffrage (30/11/2026)

Rien codé ni modifié ; pages lues seulement (deux PDF publics lus dans le dossier temporaire de la session, rien de rangé).

## 1. Ce qui existe (lu)
- **Données** : `Pytheas\monde\manche\plans_eau.json`, clé `portes` : 10 portes ; `mats` (liste de [x, y] Lambert, sans hauteur, sans couleur) présent sur **4 portes seulement** : HBF-PORTE-0001 (François Ier aval, 608951,4 / 470480,9), 0002 (François Ier amont, 609216,7 / 470715,0), 0003 (Vétillart Ouest, 606592,5 / 471100,0), PDM-PORTE-0001 (Quinette Ouest, 604849,0 / 471288,0). Absents : HBF-0004, 0005 (Tancarville Nord), 0006 (Tancarville Sud, non `cabine`), PDM-0002 (Quinette Est), PDM-0003 et 0004 (Citadelle). Les 9 autres sont `cabine: true`, donc dans `portes_fermees`.
- **Protocole** : `portes_fermees` (id triés, portes `cabine` et fermées) aux flux `monde` (l. 1736 de `PROTOCOLE_RESEAU.md`) et `etat` (l. 1579). `docs/10_physique.md` § 5.8 : « la cabine déduit 3 rouges ou 3 verts de `monde.portes_fermees` ; le rendu vient avec les modèles ».
- **Phileas** : `poste\vue3d\decor_portes.gd` (85 l.) ne lit pas `mats` ; il pose un pavé par porte fermée. `poste\vue3d\decor_balisage.gd` (193 l.) sait créer un feu (`_feu`, point lumineux `creer_feu` de `passerelle_3d.gd` l. 2004, `Feux.intensite`, portée) ; `passerelle_3d.gd::_animer_feux` (l. 1482-1520) anime `_feux + _decor_balisage.feux` : une entrée `{feu, noeud, materiau, intensite, sequence, exhibition}` avec `sequence` est jouée telle quelle (`allume_sequence`) et garde la distance prise au nœud. `socle\feux.gd::COULEURS` : blanc, rouge, vert, jaune, violet (**pas de bleu**).
- Repère SHOM déjà noté (`ecluse_plans_eau_etude.md`, `monde_port_2000_terre.md`) : mât du sas Quinette (SHOM FR100002611900001, LNDMRK-0006 + SISTAT-0001, CATLMK 7) 604 848,58 / 471 287,55, hauteur SHOM 42 m (référence verticale non fixée), HEIGHT du maître 33,43 m ESTIME, pied 4,78 m NM ; SISTAT-0002 sur le poste central (609 216,73 / 470 715,00, = `mats` de HBF-0002, 29,22 m) ; deux SISTAT CATSIT 3 à François Ier ; mât Vétillart FR100002612700001 et tour de la tête aval de l'écluse FR000002653700001 listés hors patch, sans modèle.

## 2. Sources trouvées sur les feux (Monde)
| Ouvrage | Fait | Source |
|---|---|---|
| Havre, tous sas | Signaux de trafic portés par des mâts de signaux : digue Nord (vigie), jetée Sud du pertuis Ducrocq, sas Quinette de Rochemont et François Ier, entrée des autres ouvrages ; les mouvements suivent la signalisation, les ordres de la Capitainerie prévalent. **Aucune disposition ni couleur donnée.** | *Guide du port du Havre*, HAROPA, juin 2016, § 8.13 p. 40 et chap. 9 p. 50, https://www.haropaport.com/sites/default/files/media/downloads/guide_du_port_du_havre.pdf |
| Havre, sas (sortie) | « Feux de sortie de sas positionnés aux extrémités intérieures nord des sas » : **deux feux fixes rouges horizontaux** = interdiction de mouvement, **deux feux fixes verts horizontaux** = autorisation. Valable jusqu'à nouvel ordre. Ce n'est pas le mât : il s'ajoute à lui. | GPM du Havre, avis aux usagers 2018/015, 18/01/2018, https://www.havre-port.com/avis |
| Quinette | Feux d'entrée et de sortie : rouge = « je ne m'engage pas », vert = « je peux m'engager » (nombre et disposition non dits). | Le Havre Plaisance, page Port Vauban, https://www.lehavreplaisance.com/ports-et-services/port-vauban/ |
| Quinette (SHOM) | Têtes du sas : feux fixes vert et rouge à x ≈ 604 773 (Ouest, 12 m) et 605 090 (Est, 9,6 m), plus Fl(2)W 10 s et Fl W 5 s ; mât 42 m. | Balisage maritime SHOM, tel que relevé dans `ecluse_plans_eau_etude.md` l. 18 (source primaire non relue ici) |
| Tancarville (les deux écluses) | Ancienne écluse : défense d'entrer = **3 feux rouges verticaux**, autorisation d'entrer = **3 feux verts verticaux**. Nouvelle écluse, mâts des têtes : 3 rouges verticaux = défense d'entrer ; 3 verts verticaux = défense de sortir (autorisation d'entrer) ; **1 feu bleu = autorisation de sortir en Seine** ; **clignotement = porte en manœuvre**. | Règlement particulier de police du GPM de Rouen, janvier 2015, annexe « signaux à faire aux différents mâts de signaux pour l'accès au canal de Tancarville », p. 22/24, https://www.haropaport.com/sites/default/files/media/downloads/rpp_signe_27_janvier_2015-v3_0.pdf |
| Norme | IALA R0111 : signal 2 « ne pas avancer », signal 3 « peut avancer (sens unique) », 4 « deux sens », 5 « sur ordre » ; feux généralement en colonne de 3. La disposition exacte n'a pas été lue (PDF IALA non ouvert). | https://www.iala.int/asm/marine-traffic-signal/ ; https://www.iala.int/product/r0111-signaux-de-trafic-portuaire/ |

**Non trouvé** (donc ESTIME) : hauteur des feux sur chaque mât (sauf Quinette, mât 42 m SHOM), écartement des trois feux, description du mât du Havre (3 feux ? 2 ?), portée, rythme éventuel au Havre, signal des mâts de François Ier et Vétillart. Aucun texte ouvert ne confirme « trois feux » au Havre ; la décision d'ETDEL du 14/11/2026 (3 rouges / 3 verts) est appuyée par Tancarville (RPP Rouen) seulement.

**Écarts à noter** (pas d'ordre à donner) :
1. Le signal réel est un signal d'**autorisation d'entrer/sortir**, pas un état de porte : rouge porte ouverte aussi (sas en cycle). Le simulateur n'a qu'un état de porte ; rouge = porte fermée est la simplification décidée.
2. Le rouge dit « interdit », mais le signal réel est par sens (entrée, sortie) ; ici un mât par porte donne le même état dans les deux sens.
3. Tancarville : bleu (sortie en Seine) et clignotement n'existent pas dans le modèle de porte à deux poses ; `COULEURS` n'a pas de bleu.
4. Les feux de sortie 2018/015 (2 horizontaux, aux têtes intérieures nord) ne sont pas dans `mats`.

## 3. Ce qui manque
**Monde** : (a) `mats` complets : 5 ouvrages sans mât ; une entrée par feu avec `x`, `y`, `hauteur` (m NM du foyer le plus haut), `couleurs` (« rouge »/« vert »), éventuellement `ecart` (m) et `nombre` ; positions de Quinette et du poste central déjà au SHOM ; Vétillart (FR100002612700001) et tête aval François Ier (FR000002653700001) à entrer au patch ; Tancarville et Citadelle à localiser (Google Earth, vue seule) ; (b) hauteurs : Quinette 42 m SHOM ou HEIGHT 33,43 m du maître (écart de référence à trancher), autres ESTIME (méthode proposée : LiDAR HD 0,5 m comme pour les amers, § 7.6.1) ; (c) catalogue : le mât lui-même est du décor (modèle `mat_signaux` absent de la banque : seul `bateau_feu` y ressemble de loin) ; sans modèle, un feu en l'air sur rien est acceptable en première version.

**Phileas** : lire `mats`, créer 3 points lumineux par mât (rouge ou vert), les poser à (x − e, cote − (marée + zh), −(y − n)) comme `decor_portes.gd`, les allumer selon `portes_fermees` (porte fermée : rouge ; sinon vert), jour et nuit.

## 4. Chiffrage
Plus petite conception : un mât = 3 entrées dans la liste `feux` (même forme que `DecorBalisage.feux`, `sequence` « 1 », `exhibition` 1 pour montrer le jour et la nuit), couleur commutée selon `portes_fermees` ; **aucun protocole nouveau**.

| Fichier | Changement | Lignes | Heures |
|---|---|---|---|
| `Phileas\poste\vue3d\decor_portes.gd` | `charger` lit `mats` (jusqu'à 3 nœuds par mât, via `creer_feu`) ; `regler_fermees` choisit la couleur (matériau, pas de nouveau nœud) ; `mettre_a_jour` les pose ; `feux` exposé | +45 | 1,5 |
| `Phileas\poste\passerelle_3d.gd` | `_animer_feux` : ajouter `_decor_portes.feux` à la liste (l. 1489), `creer_feu = _point_lumineux` dans `charger_portes` (l. 739) ; couleur rouge/vert prise de l'entrée plutôt que de `feu.couleur` fixe | +8 | 0,5 |
| `Phileas\socle\feux.gd` | un bleu dans `COULEURS` seulement si Tancarville est fait | +1 | 0,1 |
| Monde (fiches `[[portes]]` / `[[mats]]`, `donnees_moteur`, `plans_eau.json`) | clés `hauteur`, `couleurs` par mât ; 5 mâts à localiser et mesurer ; régénérer et recopier dans `monde\manche\` | +40 (code) + données | 3 à 5 (hauteurs LiDAR et positions comprises) |
| Essai | vue 3D hors écran, Quinette fermée puis ouverte, nuit puis jour, porte forcée fermée | — | 1 |
| Documents | `docs\10_physique.md` § 5.8, `docs\30_monde.md`, `docs\50_postes.md` | — | 0,5 |
| **Total** | | **≈ 95 lignes de code + données** | **≈ 7 à 9 h** (3 h si les 4 mâts actuels seulement, hauteurs ESTIME) |

Options plus lourdes (non recommandées maintenant) : modèle 3D du mât (banque, ~1 jour), feux de sortie horizontaux de l'avis 2018/015 (+ 2 mâts par sas, positions à lever), bleu et clignotement de Tancarville (exige un état « porte en manœuvre » serveur : protocole, hors portée).

## 5. Risques
- **Source** : disposition au Havre inconnue ; « 3 feux » reste une décision d'ETDEL, étayée par Tancarville seulement (règle 9 : à marquer ESTIME dans les commentaires).
- **Hauteurs** : référence verticale du SHOM variable d'un amer à l'autre (§ 7.6.1) ; Quinette 42 m ou 33,43 m, écart de 8,6 m sur la visibilité des feux.
- **Visibilité** : un feu fixe à 4 milles de portée (défaut `PORTEE_DEFAUT_FIXE` de `decor_balisage.gd`) ; le jour il est noyé (`Feux.seuil`) sauf proche, comportement acceptable mais à constater à l'essai.
- **Honnêteté de l'état** : seules 4 portes sur 9 visibles auraient un mât ; les 5 autres ferment sans feu (cabine incomplète, sans effet sur la physique). À dire à ETDEL.
- **Ordre de grandeur de la tâche** : petite côté Phileas ; la donnée Monde est le vrai coût.

## Références
Documents utilisés : `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` (règle 9) ; `docs\10_physique.md` § 5.8 ; `docs\30_monde.md` § 7.12, question 77 ; `docs\50_postes.md` ; `Pytheas\monde\manche\plans_eau.json` ; `Pytheas\pytheas\commun\PROTOCOLE_RESEAU.md` (l. 1579, 1736) ; `Phileas\poste\vue3d\decor_portes.gd`, `decor_balisage.gd` ; `Phileas\poste\passerelle_3d.gd` ; `Phileas\socle\feux.gd` ; `.claude\taches\journal\etude_porte_ecluse.md`, `ecluse_plans_eau_etude.md`, `monde_port_2000_terre.md`, `phileas_portes_pave.md`, `monde_maree_portes_l1.md`.
Documents utiles : Guide du port du Havre (HAROPA, juin 2016) ; avis aux usagers GPM du Havre 2018/015 ; RPP du GPM de Rouen, janvier 2015 ; IALA R0111 (Recommendation on Port Traffic Signals, éd. 1.3, déc. 2019, à lire en entier avant toute autre disposition) ; Le Havre Plaisance, Port Vauban.
