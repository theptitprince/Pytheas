<!-- ETDEL © 2026 — journal de fusion_monde, lot Antifer : jonction des faces sans centre de maille à la voisine la moins profonde, agent monde_s57, 09/12/2026 -->
# fusion_monde, Antifer : faces sans centre de maille jointes à la moins profonde de leurs voisines

## État pour une reprise
- Fait. Décision d'ETDEL du 09/12/2026 appliquée dans `outils\monde_s57\derives.py` ; `build\derives` des 39 zones
  réécrit par l'outil (passe 2) ; `build\enc`, `build\monde`, fiches, maîtres non touchés. Aucun verrou à moi.
- Scripts et sorties, scratchpad
  `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\e2adf4c3-bf66-42c0-968d-b77a02106220\scratchpad\antifer\` :
  `run.py` (dérivés de la tête dans un dossier à part, `longe` = règle d'avant), `passe1.sh` + `p1\`, `passe2.sh` +
  `p2\`, `faces.py` (morceaux qui changent de tranche) + `faces_avant_essai.txt`, `bouees.py`, `passe.py` + `cinq.log`
  (relevé des faces sans centre, critères de contrôle essayés), `longe\` (base_poole, base_southampton à la règle
  d'avant sur les MNT du matin).
- Passe 1 hors de `build` : `build\sauvegardes\derives_09_12_antifer_essai\derives\` (à retirer quand l'orchestrateur
  n'en a plus besoin).

## 1. Code
`derives.joindre` (nouvelle fonction, la boucle de `deriver` sortie telle quelle pour l'essai) : une face étroite
(sans centre de maille en eau, ou de moins de 2 × 5 cm) prend la **moins profonde** des voisines non étroites dont elle
partage un côté (longueur commune > 0), au lieu de celle qu'elle longe le plus ; de proche en proche comme avant.
Aucun seuil touché, aucun cas de lieu. Le code suit ainsi le § 7.8.2 pour les deux sortes de faces étroites (le texte
du § le disait déjà des faces de moins de 10 cm ; le code les joignait à la plus longée) ; les 7 faces attendues sont
celles du journal `fusion_monde_derives.md` § 1.1, mesurées avec cette même règle sur les deux sortes.
Essai `essai_jonction_moins_profonde` dans `essai_derives.py` : face de 1,6 m qui borde l'estran sur 2 m et longe la
tranche 5–10 m sur 40 m → estran ; une face étroite qui ne touche qu'elle suit au second tour ; entrées intactes. À la
règle d'avant il donnerait 5–10 m. Les 8 essais passent.

## 2. Contrôle : non ajouté, pas simple
Essayé dans `deriver` : la DRVAL1 de chaque face sans centre de maille, en son point intérieur, comparée au MNT.
Relevé sur les 5 zones touchées (`passe.py`, `cinq.log`) :
- la plus profonde des 9 mailles autour (critère de la clause des isobathes) : **ne voit pas** la bande d'Antifer
  (DRVAL1 5 m, 9 mailles jusqu'à 7,09 m ; prouvé : la règle d'avant passe ce contrôle) ;
- la maille sous le point : ne la voit pas non plus (7,02 m) ;
- le MNT interpolé entre centres au point la voit (3,67 m < 5 m ; 0,76 m au plus haut du bord), mais **arrête aussi
  après le remède** : le_havre 140 faces sur 146, base_douvres 12/17, base 14/25, base_seine_aval 8/15 ; la maille
  sous le point, 29/146 au Havre. Ces faces longent les quais : l'interpolation et la maille sous le point y lisent le
  MNT des mailles de terre (cote du quai, −9,5 m sous le ZH au Havre), qui n'est pas un fond.
Un contrôle juste devrait interpoler un fond sans les mailles de terre, ouvrages gardés (la cale d'Antifer est un
ouvrage, « en eau pour la carte ») : une seconde chaîne du fond de la carte, pas un contrôle simple. La seule forme
simple, « DRVAL1 ≤ celle de la voisine la moins profonde », redit `joindre` et ne prouve rien. Rien n'est donc ajouté ;
le commentaire de `deriver` le dit. Constat, non tranché : au Havre, des faces sans centre de maille au pied des quais
portent 0–2 m ou 5–10 m sur des mailles de quai ; c'est la règle « lue maille par maille » admise par la recette, et
le remède ne les change pas (mêmes tranches avant et après, hors les 2 faces ci-dessous).

## 3. Effet mesuré, toutes les zones (passe 1, hors de `build`)
Référence : `build\sauvegardes\derives_09_12_avant` (39 zones, 45 fichiers). La tête à la règle d'avant redonne cet
instantané aux mêmes octets sur antifer (u5, u4) : le reste du code n'a rien changé. **Les 39 zones passent tous les
contrôles** (centres de mailles, demi-pas des isobathes, sondes, groupe 1).
- **37 fichiers aux mêmes octets** : toutes les zones sauf ci-dessous (dont base_poole, voir § 4).
- **7 faces dans 5 cellules**, toutes vers le moins profond, toutes à l'estran, rien vers le plus profond :

| zone (cellule) | DRVAL1 avant → après | aire | lieu (Lambert Manche) |
|---|---|---|---|
| antifer (XX5ANTIF ; XX4ANAPP identique) | 5 → −11,2 | 68,8 m² | 607 189 / 489 976, pied de la cale ANT-SLCONS-0106 |
| le_havre (XX5LEHAV ; XX4LHAPP identique) | 2 → −8,5 | 32,9 m² | 604 225 / 471 065 |
| le_havre | 2 → −8,5 | 38,6 m² | 604 769 / 471 314 |
| base (XX3SEINE) | 2 → −8,2 | 4 692,1 m² | 578 931 / 448 670 |
| base | 2 → −8,2 | 483,5 m² | 632 776 / 472 441 |
| base_douvres (XX3DOVER) | 2 → −8,6 | 1 422,1 m² | 686 690 / 656 156 |
| base_seine_aval (XX3SAVAL) | 2 → −8,2 | 496,0 m² | 632 848 / 472 448 |

Isobathes : antifer, 0, 2 et 5 m déplacées de 2,63 m au plus (37 m retirés, 45 m ajoutés chacune) ; base, 0 et 2 m
de 18,0 et 14,8 m au plus. Sondes : mêmes nombres partout. C'est l'effet annoncé (7 faces, 5 cellules ; surfaces du
journal `fusion_monde_derives.md` au dixième près).

## 4. Bouées du matin (d568b9b), séparées du remède
base_poole et base_southampton rejouées sur les MNT du matin à la règle d'avant (`longe\`) et à la nouvelle :
- **remède seul** (règle d'avant → nouvelle) : aucun effet, mêmes octets dans les deux zones ;
- **bouées seules** (instantané → règle d'avant) : base_poole aux mêmes octets (3 mailles relevées de 1 cm ne
  franchissent aucune isobathe) ; base_southampton : isobathes 0, 2, 5 et 10 m déplacées de **1 cm** au plus sur 68 à
  83 m, à 80 m de SG 8 (BSOT-BOYLAT-0005), 4 liserés de 0,3 à 0,5 m² (1,6 m²) vers le plus profond : la carte suit le
  MNT creusé de 1 cm, contrôles passés (jamais plus profonde que le fond) ;
- DEPARE sous les 4 bouées : BPOO-BOYLAT-0022, -0030, -0045 à DRVAL1 −3,4 ; BSOT-BOYLAT-0005 à −4,6 : **estran**, comme
  avant.

## 5. Dérivés écrits (passe 2)
`python -m outils.monde_s57.derives --zone <z>` sur les 39 zones (code ef8e446), une à la fois : toutes passent leurs
contrôles (contrôle au demi-pas compris). Les 45 fichiers de `build\derives` sont **aux mêmes octets** que ceux de la
passe 1 (même code, dossier à part) : deux passes concordantes. Les 37 autres fichiers sont ceux de l'instantané.
Empreintes SHA-256 (12 premiers caractères) des fichiers qui changent ou que touchent les bouées :
antifer 92dbaec87568 (u5), 42a64f62221e (u4) ; le_havre 40322ffebf9c (u5), 62ad71d2584a (u4) ; base 14597359cffc ;
base_douvres cb2da24e13da ; base_seine_aval 40f2116b2cc1 ; base_poole 487c337c9ffd ; base_southampton eba4aaf206cd.
DEPARE sous les 4 bouées dans `build\derives` : −3,4 (Poole, les trois), −4,6 (SG 8), estran.
`build\enc` n'est pas refait : les cellules XX5ANTIF, XX4ANAPP, XX5LEHAV, XX4LHAPP, XX3SEINE, XX3DOVER, XX3SAVAL (remède)
et XX3SOUTH (bouées) changeront à l'exportation.

## Texte proposé pour `docs\30_monde.md` § 7.8.2
Remplacer « une face de moins de 10 cm rejoint sa voisine la moins profonde » par : « une face de moins de 10 cm ou sans
centre de maille rejoint la moins profonde des voisines dont elle partage un côté (bande d'Antifer au pied de la cale
ANT-SLCONS-0106, 09/12/2026). »

## Questions
Aucune nouvelle. Reste ouvert, au jugement de l'orchestrateur : faut-il un contrôle des faces sans centre sur un fond
sans les mailles de terre (§ 2) ?

## Références
Documents utilisés : `docs\30_monde.md` § 7.8.2 ; `.claude\taches\journal\fusion_monde.md` (§ 2.5, question 2),
`fusion_monde_derives.md` (§ 1, § 1.1), `fusion_monde_editions.md`, `fusion_monde_bouees.md` ;
`outils\monde_s57\derives.py`, `essai_derives.py`.
Documents utiles : S-57 App. B.1 (spécification de produit ENC, éd. 2.0), § 3.10.1 ; UOC éd. 4.4.0, § 5.4.3.
