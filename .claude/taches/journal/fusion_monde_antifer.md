<!-- ETDEL © 2026 — journal de fusion_monde, lot Antifer : jonction des faces sans centre de maille à la voisine la moins profonde, agent monde_s57, 09/12/2026 -->
# fusion_monde, Antifer : faces sans centre de maille jointes à la moins profonde de leurs voisines

## État pour une reprise
- Remède fait (ef8e446) ; `build\derives` des 39 zones réécrit par l'outil (passes 2 et 3, mêmes octets) ;
  `build\enc`, `build\monde`, fiches, maîtres non touchés. Aucun verrou à moi.
- **Arrêt sur un point hors de la décision** : le contrôle qui voit la bande d'Antifer (3fb8827) arrête base sur trois
  faces d'avant le remède ; retiré (fb7117a), options au § 2 et en question 1.
- Scripts et sorties, scratchpad
  `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\e2adf4c3-bf66-42c0-968d-b77a02106220\scratchpad\antifer\` :
  `run.py` (dérivés de la tête dans un dossier à part, `longe` = règle d'avant), `passe1.sh` + `p1\`, `passe2.sh` +
  `p2\`, `passe3.sh` + `p3\`, `diag2.py` (critère du contrôle), `diag3.py` (faces de base), `preuve_longe\`, `faces.py` (morceaux qui changent de tranche) + `faces_avant_essai.txt`, `bouees.py`, `passe.py` + `cinq.log`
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

## 2. Contrôle des faces sans centre de maille : trouvé, essayé, retiré
Le contrôle (3fb8827) : en fin de `deriver`, toute face sans centre de maille en eau a une DRVAL1 qui n'est pas plus
profonde que la moins profonde des mailles **hors des terres** du maître qu'elle touche (mailles d'ouvrage comprises :
la cale d'Antifer est un ouvrage, « en eau pour la carte ») ; une face qui ne touche que des mailles de terre n'est pas
jugée (3 éclats de 0,6 à 4,5 m²). Une douzaine de lignes, sur des tableaux déjà là.
- Preuve sur Antifer, hors de `build` : la tête avec la règle d'avant **s'arrête**, « face sans centre de maille plus
  profonde que le MNT : DRVAL1 5.0 m, fond -2.29 m, en x = 607189.4, y = 489976.4 » ; avec la règle nouvelle elle passe.
  Il ne voit pas les 6 autres faces du remède (le_havre et base_seine_aval passent aussi à la règle d'avant : leurs
  faces à 2–5 m ne touchent aucune maille hors terre moins profonde que 2 m).
- Passe 3 (`build\derives`, 39 zones, avec ce contrôle) : 38 zones passent (833 faces jugées) ; **base s'arrête** :
  « DRVAL1 2.0 m, fond -7.01 m, en x = 629598.0, y = 470741.2 ». Relevé (`diag3.py`) : trois faces, toutes en 2–5 m
  (DRVAL1 2) ; le fond de la carte en leur point est à l'estran (−1,27, −2,34, +1,00 m) ; chacune touche une maille ni
  terre ni ouvrage du maître dont le MNT est à 7 à 8 m au-dessus du ZH, à côté de mailles à 2,3–3,0 m :
  - 292,1 m² en 629 598 / 470 741, maille 629 612,5 / 470 762,5 à −7,01 m ;
  - 114,3 m² et 97,0 m² en 577 563 / 444 952 et 577 555 / 444 952, maille 577 562,5 / 444 937,5 à −8,32 m.
  Leurs seules voisines non étroites sont à 2–5 m : la jonction, à la règle d'avant comme à la nouvelle, les y met
  (journal `fusion_monde_derives.md` § 1.1 : « propre 0, longe 2, moins 2 » en 629 598 / 470 741). **Défaut d'avant le
  remède**, que les contrôles existants ne voient pas (aucun centre de maille dans ces faces) : 503 m² de carte à 2–5 m
  sur une maille en eau du maître dont le MNT est à 7–8 m au-dessus du ZH.
- Le contrôle laissé, l'outil refuse base ; le traiter sort de la décision (règle de jonction ou maître de base). Je
  l'ai donc retiré (fb7117a) ; `build\derivesase` est celui du remède (écrit avant le contrôle, mêmes octets qu'aux
  passes 1 et 2). Options : question 1.
Critères écartés auparavant (`passe.py`, `cinq.log`), lus au point intérieur de la face, terres comprises : la plus
profonde des 9 mailles autour (clause des isobathes : 7,09 m, ne voit pas la bande) ; la maille sous le point (7,02 m,
ne la voit pas) ; le MNT interpolé (3,67 m, la voit, mais arrête aussi après le remède 140 faces sur 146 au Havre, au
pied des quais, où il lit la cote des mailles de terre).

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
de 18,0 et 14,8 m au plus. Sondes : mêmes nombres dans les 5 cellules (comparées une à une). C'est l'effet annoncé (7 faces, 5 cellules ; surfaces du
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

## 5. Dérivés écrits (passes 2 et 3)
`python -m outils.monde_s57.derives --zone <z>` sur les 39 zones (code ef8e446), une à la fois : toutes passent leurs
contrôles (contrôle au demi-pas compris). Les 45 fichiers de `build\derives` sont **aux mêmes octets** que ceux de la
passe 1 (même code, dossier à part) : deux passes concordantes. Les 37 autres fichiers sont ceux de l'instantané.
Empreintes SHA-256 (12 premiers caractères) des fichiers qui changent ou que touchent les bouées :
antifer 92dbaec87568 (u5), 42a64f62221e (u4) ; le_havre 40322ffebf9c (u5), 62ad71d2584a (u4) ; base 14597359cffc ;
base_douvres cb2da24e13da ; base_seine_aval 40f2116b2cc1 ; base_poole 487c337c9ffd ; base_southampton eba4aaf206cd.
Passe 3, même commande avec le contrôle du § 2 (3fb8827, sorties écrites avant les contrôles) : les 45 fichiers
encore aux mêmes octets ; base sort en erreur sur ce contrôle seul. Le code laissé (fb7117a puis le commentaire) ne
change rien aux sorties.
DEPARE sous les 4 bouées dans `build\derives` : −3,4 (Poole, les trois), −4,6 (SG 8), estran.
`build\enc` n'est pas refait : les cellules XX5ANTIF, XX4ANAPP, XX5LEHAV, XX4LHAPP, XX3SEINE, XX3DOVER, XX3SAVAL (remède)
et XX3SOUTH (bouées) changeront à l'exportation.

## Texte proposé pour `docs\30_monde.md` § 7.8.2
Remplacer « une face de moins de 10 cm rejoint sa voisine la moins profonde » par : « une face de moins de 10 cm ou sans
centre de maille rejoint la moins profonde des voisines dont elle partage un côté (bande d'Antifer au pied de la cale
ANT-SLCONS-0106, 09/12/2026). »

## Questions
1. Les trois faces de base (§ 2 : 503 m² à 2–5 m, sans centre de maille, sur des mailles en eau du maître à 7–8 m
   au-dessus du ZH, en 629 598 / 470 741 et 577 560 / 444 952) et le contrôle qui les voit. Options :
   a. remettre le contrôle (3fb8827) et corriger la source : regarder ces deux lieux du maître de base (eau du maître
      sur un MNT de terre : trait de côte ou fond à reprendre), puis rejouer base ;
   b. remettre le contrôle et changer la jonction : une face sans centre de maille dont toutes les voisines sont plus
      profondes que la maille hors terre la moins profonde qu'elle touche prend la tranche de cette maille (règle
      nouvelle, à décider ; elle ferait de petits estrans isolés) ;
   c. rester sans contrôle et lister ces faces comme écart connu.
   Défaut : c jusqu'à la décision (état laissé : fb7117a), avec a comme suite proposée.

## Références
Documents utilisés : `docs\30_monde.md` § 7.8.2 ; `.claude\taches\journal\fusion_monde.md` (§ 2.5, question 2),
`fusion_monde_derives.md` (§ 1, § 1.1), `fusion_monde_editions.md`, `fusion_monde_bouees.md` ;
`outils\monde_s57\derives.py`, `essai_derives.py`.
Documents utiles : S-57 App. B.1 (spécification de produit ENC, éd. 2.0), § 3.10.1 ; UOC éd. 4.4.0, § 5.4.3.
