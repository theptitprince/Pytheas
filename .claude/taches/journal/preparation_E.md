<!-- ETDEL © 2026 — journal de la tâche preparation_E (agent monde_s57), 01/12/2026 -->
# Préparation de la chaîne E : MNT, empreintes, dérivés, cellules, éditions (commit 97b5874, `chantier/fusion_seine`)
1. **MNT refaits** (`base_fonds`, une passe chacun ; seul `ok` final en échec, sur l'empreinte périmée) : opale fce3c850 → 3ac767ac, brighton ef55bb9c → fb8d8d28, hastings ff3d9693 → ad76b43c, douvres 287f8523 → b8788ec1, flandre 3cceaeda → 66375b63, beachy_head f39be0b4 → a232838f. Ces six valeurs sont celles du journal `comblage`. Les trois autres : wight 45f14af5 → da2b9e6c (1 841 mailles = 1 830 du comblage + 11 de Wootton), solent d29bd00e → 489f6e6b (4 893 = 4 124 + 11 + 734 de la Test + 24 de Red Funnel), base 52276560 → c46f7ccc (14 mailles de Tancarville).
2. **Empreintes** reportées, cause en commentaire. Les 34 fenêtres de base concordent (`sha256sum`) ; les 25 autres n'ont changé ni de fiche ni de maître, et le journal `comblage` les dit inchangées. Fines : MNT versionnés, `git status` propre.
3. **Dérivés et exporteur**, 35 zones, deux balayages complets : `build/derives` p1 = p2, `build/enc` pA = p2 (SHA-256 de tous les fichiers). Exporteur de `essai` en échec : LNDMRK sans CONVIS, défaut antérieur (règle du 13/11, 4dd9d7f), hors du monde.
4. **Cellules contre `monde_D`**, enregistrement par enregistrement au FIDN près : 29 égales, à l'édition du distribué ; 11 changées, à l'édition + 1 du 01/12/2026 :
   - balisage : XX3BRIGH 2, DOVER 2, SOLNT 2, WIGHT 2, avec en plus le comblage, r64 (BRIGH, SOLNT), Wootton (WIGHT, SOLNT), la Test et Red Funnel (SOLNT) ;
   - comblage : BEACH 3, HASTI 3 ; OPALE et FLAND gardent des dérivés identiques ;
   - r64 : XX5ANTIF 3, XX4ANAPP 3, BESIN 6, HAGUE 4 ;
   - hors liste : **XX3SEINE 12**, par le chenal de Tancarville au MNT de `base` ; r64 laissait les dérivés de `base` identiques.
5. **maree_cours_eau non relancé.** Depuis sa dernière sortie (d1f9d90), son code n'a pas changé ; dans les fiches, seuls `[[fonds.chenaux]]`, `[sources]` et `[mentions]` changent ; LNDARE_A et SLCONS_A des cinq maîtres changés sont égales. Mais il lit `build/monde/tuiles/9/*/fonds_25.json` : si les grilles de la chaîne E changent le couloir de la Seine (Tancarville), il est à relancer après elles.
6. **Non fait, non vérifié** : MNT sans seconde passe (empreintes du comblage retrouvées au bit) ; maîtres de base non refaits par `base_terre` sur la tête fusionnée ; aucune vue OpenCPN ni recette ; CATALOG.031 de `build/enc` non comparé à celui du distribué. Scripts et journaux : scratchpad `prepE\`.
7. **Reprise du 02/12/2026 après `solent_isobathe`** (0beb335 puis 0bd736e). Règle : entre nœuds à terre, une isobathe ne passe que si le MNT atteint son niveau sous l'un d'eux.
   - `derives` et l'exporteur ont tourné sur les 36 zones, en deux balayages : `build/derives` s1 = s2 et `build/enc` s1 = s2 (SHA-256). Seuls changent les dérivés d'antifer, base_bessin, base_brighton, base_hague et base_solent. L'exporteur de `essai` échoue toujours, comme avant.
   - **Éditions.** XX5ANTIF, XX4ANAPP, XX3BESIN et XX3HAGUE sont redevenues égales au distribué : elles reprennent ses éditions (2, 2, 5, 3) et sa date. Leur exporteur est repassé deux fois, aux mêmes octets.
   - **Restent + 1 du distribué** : XX3SEINE 12, BEACH 3, WIGHT 2, SOLNT 2, HASTI 3, DOVER 2, BRIGH 2. r64 est ôté des causes de BRIGH et SOLNT.
   - `CATALOG.031` : 41 entrées = les fichiers du dossier, et les 40 CRC sont justes.
   - La clause « points d'isobathe » de la recette, rejouée sur les dérivés et les cellules de `build/enc` des 35 zones, donne 0 excès.
   - **Poole** (253 b5e907f, MNT 7bf96e0d, rejeu de `fil.py` sans écriture) : **9 mailles en défaut**, celles d'avant r64, à Holes Bay et à Christchurch. La règle rouvre le fil.
   - Scripts : `prepE\` (`isobathes_toutes.py`, `catalogue.py`, `s1.txt`, `s2.txt`, `vsD_ed.txt`, `isobathes_toutes.txt`).
## Références
Utilisés : tâche `preparation_E`, cadre `monde_cadre_30_11` ; journaux `comblage`, `tancarville`, `monde_wootton_254_172`, `r64` ; `base_fonds.py`, `derives.py`, `exporteur.py`, `paquet.py` (`_comparer_a_l_edition`), `maree_cours_eau.py`. Utiles : `docs/30_monde.md` § 7.11.3.
