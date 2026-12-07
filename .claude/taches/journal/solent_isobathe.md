<!-- ETDEL © 2026 — journal de la tâche solent_isobathe (agent monde_s57), 02/12/2026 -->
# solent_isobathe : 7 points d'isobathe plus profonds que le fond dans base_solent
1. **Les 7 points.** Ce sont tous des points de l'isobathe de 0 m (VALDCO 0), sur deux sites en Lambert Manche :
   - x 535298,2 à 535298,5, y 611351 à 611371 : excès de 0,35 m ;
   - x 535576,0 à 535576,3, y 611322 à 611326 : excès de 0,56 m.
   C'est 50,7501 N 0,8332 O, soit le site de 1,87 ha relevé par r64. Les 3×3 mailles autour sont à −4,73 m sous le ZH (4,7 m au-dessus), sauf une à −0,35 et une à −0,56.
2. **Fond livré égal au MNT maître** en ces points (niveau fonds_25, mêmes valeurs). Ce n'est donc pas un écart entre la grille du monde et celle des dérivés.
3. **Cause : r64.** On a refait les dérivés u3 de base_solent dans le scratchpad, sur le même MNT et le même maître, sans l'argument `eau` (sans r64). Résultat : 0 point en excès, contre 7 avec r64. Le mécanisme, sur le carré 1946,1652 :
   - les quatre nœuds sont à terre ;
   - leurs fonds sont prêtés par `sans_terre` : −0,60 et +0,79 m, venus de deux eaux différentes ;
   - un chenal du maître traverse le carré, et r64 y garde le segment de 0 m qui passe à la rencontre des deux fonds prêtés. Le MNT, lui, n'atteint 0 m sous aucun nœud.
   Le comblage seul n'est pas en cause. r64 sur le MNT d'avant le comblage n'a pas été essayé.
4. **Remède**, dans `outils/monde_s57/derives.py` (`isobathes` et son appel). Dans un carré gardé par `eau` seule, un niveau ne passe que si le fond du MNT l'atteint sous l'un des quatre nœuds. Tout point du carré a ces quatre mailles parmi ses neuf voisines : c'est exactement la règle de la recette. Les carrés qui touchent l'eau (`en_eau`) ne changent pas.
   - Essai `essai_derives` : 7 ok. Le fil de Poole est toujours coupé : son MNT atteint +0,50 m, valeur `# ESTIME` de l'essai. Il y a un cas Solent nouveau, avec un témoin.
   - Hors ligne, sur le fond capté : 36 segments ôtés sur 74 060, aucun ajouté.
5. **base_solent régénérée** (outils de la chaîne, dans `build/` de fusion_seine) :
   - `derives` : deux passes aux mêmes octets (158d6031), identiques aux dérivés sans r64. 2,0 ha repassent de 0–2 m à l'estran (1,87 ha à 50,7507 N 0,8330 O et 0,13 ha à 50,8382 N 0,9861 O). DEPCNT passe de 255 à 248, SOUNDG ne change pas. Tous les contrôles de derives sont ok.
   - `exporteur --zone base_solent` : deux passes aux mêmes octets (XX3SOLNT.000 c6bdf4f8), raccords ok. L'édition reste 2 (DSID EDTN relu).
   - Clause « points d'isobathe » de la recette, rejouée par script sur les dérivés et sur `build/enc/ENC_ROOT/XX3SOLNT.000` : 0 excès sur 98 333 points.
6. **Non fait, non vérifié.**
   - `build/monde/ecdis/ENC_ROOT/XX3SOLNT.000`, celui que lit la recette `--monde`, n'est pas rafraîchi : `paquet.py` refait tout le monde. La recette entière n'est pas rejouée, ni les clauses DRVAL1 et sondes, en dehors de ce que vérifie derives.
   - Les autres zones que r64 avait changées ne sont pas régénérées : base_poole (le fil de Holes Bay et de Christchurch, à revérifier : il ne reste coupé que si le MNT atteint 0 m sous un nœud), XX5ANTIF et XX4ANAPP (le coin de 0,8 m²), XX3BESIN, XX3HAGUE, XX3BRIGH, ni les bases sans dérivés (auge, douve, risle, saint_lo).
7. **Pour `docs/30_monde.md`, question 64** (non édité) : « Complété le 02/12/2026 : dans un carré gardé par l'eau de la carte seule, un niveau ne passe que si le MNT l'atteint sous l'un de ses nœuds (base_solent, 2,0 ha rendus à l'estran). »
8. **Généralisation aux 35 zones** : voir `preparation_E` point 7. Poole n'est plus fermé : 9 mailles en défaut, comme avant r64.
9. **Pourquoi derives et l'exporteur passaient.** Les trois contrôles lisent le même fond, le MNT sous le ZH, et à la même précision (1 mm). Ils ne jugent pas les mêmes points.
   - derives et l'exporteur jugent le DRVAL1 aux centres de mailles qui sont dans une DEPARE et hors des terres, et les sondes.
   - La recette juge en plus chaque point d'isobathe (DEPCNT semé au demi-pas) sur la plus profonde des neuf mailles autour, terres comprises.
   - La face 0–2 m du chenal n'avait aucun centre de maille hors des terres : rien n'y était jugé.
   - Remède (non fait) : dans `deriver`, ajouter le contrôle de la recette. On sème DEPCNT au demi-pas et on vérifie VALDCO ≤ max des 3×3 de `profondeur` autour de la maille du point.
10. **Remède pour fermer à la fois Poole et le Solent (non fait).** Le défaut vient de ce que les nœuds à terre portent le fond que `sans_terre` leur prête, et non le MNT. Il faudrait que le passage d'un niveau dans les carrés gardés par l'eau seule suive le MNT : par exemple, aux nœuds à terre de ces carrés, min(fond prêté, profondeur du MNT). L'isobathe de 0 m irait alors à l'embouchure du fil, là où le MNT atteint 0, et tout le fil irait à l'estran. Mais le côté d'un carré est commun à ses voisins, et le fond y est lu une seule fois : changer le fond des nœuds à terre touche aussi les carrés côtiers ordinaires, donc les isobathes et les faces de nombreuses cellules. Ce n'est plus borné ; c'est à décider.
## Références
Utilisés : `outils/monde_s57/derives.py`, `outils/monde_recette/recette.py` (carte_fond), journal `r64`, `build/recette/manche/rapport.md`. Scripts : scratchpad de la session (`sonde.py`, `capter.py`, `hors_ligne.py`, `comparer.py`, `cellule.py`, `sans_r64/`, `build_avant/`). Utiles : `docs/30_monde.md` questions 64 et 66.
