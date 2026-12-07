# Recherche des portées nominales manquantes des feux flottants (balisage_base, monde a5be8f27ce7a)

Date : 30/11/2026. Lecture seule de `chantiers\balisage_base\build\monde\balisage.json` ; aucun outil ni aucune donnée du monde modifié. Scripts de travail : `scratchpad\portees\` (liste.py, near.py, osm.py, ecrire.py).

## Résumé

- Liste : **113 objets** sans portée (VALNMR absent ou nul) : objets `LIGHTS` dont le support est une bouée (BOYLAT, BOYCAR, BOYSPP) ou un LITVES, plus les objets `LITVES` eux-mêmes. Les attributs de feu sont portés par l'objet `LIGHTS`, pas par la bouée ; BOYISD, BOYSAW et LITFLT n'ont ici aucun feu sans portée. (La consigne annonçait environ 111.)
- **Portée trouvée : 3 sur 113** (Sandettie LITVES, SCENES à confirmer, Greenwich LITVES sans feu ; correction du 30/11 : BLSU-LIGHTS-0007 est le feu de mouillage, sans portée publiée).
- Deux feux sont listés par la Pub 114 sans portée imprimée (CS2, CS4) ; MPC n'y figure que comme RACON. **La Pub 114 ne liste aucune bouée de chenal ou de port** (Dunkerque avant-port Ouest, Le Havre, Seine, Cherbourg, Flandre), seulement leurs feux fixes, comme le note déjà `docs/30_monde.md` § 7.4.2. Les priorités demandées (Dunkerque, Le Havre, Cherbourg) n'ont donc rien donné.
- OpenSeaMap (instantané local, rayon 150 m) donne une valeur pour 18 objets, colonne de comparaison.

## Sources employées et accès

- **NGA Pub 114, édition août 2026** : déjà dans `Monde\sources\telechargements\msi_nga\NGA_LoL_Pub114.pdf` (copie Wayback, `source.toml` existant), lue par `pdftotext -layout` ; msi.nga.mil non sollicité (503 signalé). Aucun nouveau PDF téléchargé, rien à ranger dans `telechargements\pub114\`.
- **Livre des feux du SHOM** : non consultable sans compte (WFS 401), non utilisé, rien contourné.
- **DIRM MEMN** (décisions de balisage) : les PDF répondent HTTP 403 à l'outil de lecture ; seuls des résumés de résultats de recherche ont été lus.
- **Trinity House** : recherche faite, aucune fiche de portée pour Owers, East Borough Head ou autres.
- **Port de Dunkerque, Guide portuaire 2026** : lu, aucun tableau de bouées.
- **OpenSeaMap** : comparaison seulement.

## Tableau

Zone indicative d'après la position. Colonne OSM : `seamark:light:range` du nœud OSM le plus proche (≤ 150 m) avec distance et caractère ; ne prime pas.

| Identifiant | Nom | Support | Position WGS84 | Caractère | Couleur | Zone | Portée (M) | Source | OSM (comparaison) |
|---|---|---|---|---|---|---|---|---|---|
| BHAG-LIGHTS-0009 |  | BOYLAT | 49.67342, -1.64857 | Fl(1) 4s | rouge | Cherbourg |  |  | 24 M (109 m, Fl 15s) |
| BHAG-LIGHTS-0012 |  | BOYSPP | 49.67257, -1.62992 | Fl(2+1) 10s | jaune | Cherbourg |  |  |  |
| BHAG-LIGHTS-0017 | BN4 | BOYSPP | 49.65293, -1.62117 | Fl(1) 4s | jaune | Cherbourg |  |  |  |
| BHAG-LIGHTS-0016 | BN3 | BOYSPP | 49.65558, -1.62017 | Fl(1) 4s | jaune | Cherbourg |  |  |  |
| BHAG-LIGHTS-0015 | BN2 | BOYSPP | 49.64979, -1.61962 | Fl(1) 4s | jaune | Cherbourg |  |  |  |
| BHAG-LIGHTS-0014 | BN1 | BOYSPP | 49.65702, -1.61643 | Fl(1) 4s | jaune | Cherbourg |  |  | 8 M (116 m, F) |
| BLSU-LIGHTS-0001 | Owers | BOYCAR | 50.64317, -0.68483 | Q+LFl(6)(1) 15s | blanc | Sussex / Kent (Angleterre) |  |  |  |
| BLSU-LIGHTS-0002 | East Borough Head | BOYCAR | 50.69181, -0.65176 | Q(3) 10s | blanc | Sussex / Kent (Angleterre) |  |  |  |
| BLSU-LIGHTS-0004 | Rustington Waverider | BOYSPP | 50.73419, -0.49567 | Fl(5) 20s | jaune | Sussex / Kent (Angleterre) |  |  |  |
| BLSU-LIGHTS-0005 |  | BOYSPP | 50.53504, -0.49327 | Fl(1) 5s | jaune | Sussex / Kent (Angleterre) |  |  |  |
| BASE-LIGHTS-0081 | No5 | BOYLAT | 49.30715, -0.24537 | Fl(2) 6s | vert | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0079 | No3 | BOYLAT | 49.31290, -0.24483 | Fl(1) 4s | vert | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0082 | No6 | BOYLAT | 49.30683, -0.24247 | Fl(2) 6s | rouge | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0080 | No4 | BOYLAT | 49.31273, -0.24150 | Fl(1) 4s | rouge | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0078 | No2 | BOYLAT | 49.31957, -0.24033 | Q(1) 1s | rouge | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0093 | Houlographe | BOYSPP | 49.47111, -0.17842 | Fl(1) 4s | jaune | Le Havre / baie de Seine |  |  |  |
| BFEC-LIGHTS-0002 | A8 | BOYLAT | 49.75415, -0.10677 | Iso(1) 4s | rouge | Le Havre / Antifer (approches) |  |  |  |
| BASE-LIGHTS-0020 | A9 | BOYLAT | 49.73809, -0.10469 | Q(1) 1s | vert | Le Havre / Antifer (approches) |  |  | 2 M (101 m, Q, A9) |
| BLSU-LIGHTS-0003 | CS1 | BOYSPP | 50.56178, -0.06553 | Fl(1) 2.5s | jaune | Sussex / Kent (Angleterre) |  |  |  |
| BASE-LIGHTS-0098 | MO6 | BOYSPP | 49.44690, -0.06157 | VQ(1) 0.5s | jaune | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0021 | A14 | BOYLAT | 49.73100, -0.04850 | Q(1) 1s | rouge | Le Havre / Antifer (approches) |  |  | 4 M (74 m, Q, A14) |
| BASE-LIGHTS-0022 | A16 | BOYLAT | 49.71642, -0.00802 | Q(1) 1s | rouge | Le Havre / Antifer (approches) |  |  | 2 M (2 m, Q, A16) |
| BLSU-LIGHTS-0007 | Greenwich Lightvessel | LITVES | 50.40897, -0.00159 | F (feu de mouillage) | blanc | Sussex / Kent (Angleterre) | non publiée | CORRECTION 30/11 : feu fixe de mouillage (F.W. riding light) ; la Pub 114 n° 1128 ne donne de portée (15) que pour le feu principal Fl.W 5 s, déjà au monde (BLSU-LIGHTS-0006, 15 M) | 15 M (nœud du feu principal) |
| BLSU-LITVES-0001 | Greenwich Lightvessel | LITVES | 50.40897, -0.00159 | None | rouge | Sussex / Kent (Angleterre) | 15 | objet LITVES du même navire-feu : entrée Pub 114 n° 1128 | 15 M (0 m, Fl 5s, Greenwich Lightvessel) |
| BHAS-LIGHTS-0001 |  | BOYLAT | 50.76333, 0.00733 | Q(1) 1s | rouge | Sussex / Kent (Angleterre) |  |  |  |
| BASE-LIGHTS-0094 | Dépôt de déblais | BOYSPP | 49.55130, 0.02588 | Fl(1) 4s | jaune | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0023 | A17 | BOYLAT | 49.69307, 0.02857 | Iso(1) 4s | vert | Le Havre / Antifer (approches) |  |  | 4 M (107 m, Iso 4s, A17) |
| BASE-LIGHTS-0101 | GBR1 | BOYSPP | 49.48083, 0.03080 | Fl(1) 4s | jaune | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0102 | GBR2 | BOYSPP | 49.48002, 0.03132 | Fl(1) 4s | jaune | Le Havre / baie de Seine |  |  |  |
| BASE-LIGHTS-0100 | SCENES | BOYSPP | 49.48073, 0.03220 | Fl(5) 20s | jaune | Le Havre / baie de Seine | 2 | DIRM MEMN décision 2024-76-0008 (SCENES, 49°28,844'N 000°01,932'E, Y Fl(5) 20 s, 2 M) ; lu par résumé de recherche, PDF refusé (403) : à confirmer |  |
| BASE-LIGHTS-0024 | A18 | BOYLAT | 49.70042, 0.03598 | Q(1) 1s | rouge | Le Havre / Antifer (approches) |  |  | 4 M (147 m, Q, A18) |
| ANT-LIGHTS-0010 | A20 | BOYLAT | 49.68882, 0.05913 | VQ(1) 0.5s | rouge | Le Havre / Antifer (approches) |  |  | 4 M (83 m, VQ, A20) |
| ANT-LIGHTS-0007 | A21 | BOYLAT | 49.67310, 0.07470 | Iso(1) 4s | vert | Le Havre / Antifer (approches) |  |  | 4 M (33 m, Iso 4s, A21) |
| BHAS-LIGHTS-0004 | Seaford Waverider | BOYSPP | 50.76655, 0.07598 | Fl(5) 20s | jaune | Sussex / Kent (Angleterre) |  |  |  |
| ANT-LIGHTS-0008 | A22 | BOYLAT | 49.67777, 0.08072 | Q(1) 1s | rouge | Le Havre / Antifer (approches) |  |  | 4 M (93 m, Q, A22) |
| ANT-LIGHTS-0011 |  | BOYSPP | 49.65748, 0.14557 | Fl(4) 5s | jaune | Le Havre / Antifer (approches) |  |  | 2 M (103 m, Q, A29) |
| BASE-LIGHTS-0012 | No26 | BOYCAR | 49.43288, 0.30307 | VQ+LFl(6)(1) 10s | blanc | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0067 | No25 | BOYLAT | 49.43095, 0.30375 | Q(1) 1.2s | vert | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0069 | No28 | BOYLAT | 49.43623, 0.33245 | Fl(1) 4s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0068 | No27 | BOYLAT | 49.43465, 0.33432 | Fl(1) 4s | vert | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0071 | No30 | BOYLAT | 49.43995, 0.35817 | Fl(2) 6s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0070 | No29 | BOYLAT | 49.43817, 0.35915 | Fl(2) 6s | vert | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0072 | No32 | BOYLAT | 49.44725, 0.39675 | Fl(3) 12s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BHAS-LIGHTS-0003 | Pevensey Bay Waverider | BOYSPP | 50.78327, 0.41600 | Fl(5) 20s | jaune | Sussex / Kent (Angleterre) |  |  |  |
| BHAS-LIGHTS-0002 |  | BOYLAT | 50.73706, 0.43280 | Fl(1) 20s | rouge | Sussex / Kent (Angleterre) |  |  |  |
| BASE-LIGHTS-0073 | No34 | BOYLAT | 49.46308, 0.44312 | Q(1) 1s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0085 | Tancarville | BOYLAT | 49.47322, 0.46746 | Q(1) 1s | vert | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0074 | R1 | BOYLAT | 49.48196, 0.48298 | VQ(1) 0.5s | vert | Seine (estuaire et fleuve) |  |  |  |
| BASE-LIGHTS-0075 | R3 | BOYLAT | 49.48524, 0.49365 | Q(1) 1s | vert | Seine (estuaire et fleuve) |  |  |  |
| BSAV-LIGHTS-0001 | R7 | BOYLAT | 49.48548, 0.50433 | Iso(1) 4s | vert | Seine (estuaire et fleuve) |  |  |  |
| BSAV-LIGHTS-0002 | R9 | BOYLAT | 49.48362, 0.51105 | Fl(1) 4s | vert | Seine (estuaire et fleuve) |  |  |  |
| BSAV-LIGHTS-0003 | Quillebeuf | BOYLAT | 49.48080, 0.52059 | VQ(1) 0.5s | vert | Seine (estuaire et fleuve) |  |  |  |
| BBHD-LIGHTS-0001 | CS2 | BOYSPP | 50.65287, 0.54360 | Fl(1) 5s | jaune | Sussex / Kent (Angleterre) |  |  |  |
| BSAV-LIGHTS-0004 | Petiville | BOYLAT | 49.42958, 0.59983 | VQ(1) 0.5s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BSAV-LIGHTS-0005 | Vieux Port Nord | BOYLAT | 49.43289, 0.62099 | Q(1) 1s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BSAV-LIGHTS-0006 | VNAV | BOYLAT | 49.45068, 0.65271 | VQ(1) 0.5s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BSAV-LIGHTS-0007 | VNAM | BOYLAT | 49.45974, 0.66368 | Q(1) 1s | rouge | Seine (estuaire et fleuve) |  |  |  |
| BDIE-LIGHTS-0002 | DI | BOYCAR | 49.95267, 1.01978 | VQ(3) 5s | blanc | Manche Est (Dieppe, Penly) |  |  |  |
| BDIE-LIGHTS-0004 | Penly 2 | BOYSPP | 49.99693, 1.20655 | Fl(1) 4s | jaune | Manche Est (Dieppe, Penly) |  |  |  |
| BDIE-LIGHTS-0010 |  | BOYSPP | 50.24918, 1.33532 | Fl(4) 15s | jaune | Pas de Calais / Goodwin |  |  |  |
| BOPA-LIGHTS-0002 | SW Goodwin | BOYCAR | 51.14167, 1.48133 | Q+LFl(6)(1) 15s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BOPA-LIGHTS-0031 | CS4 | BOYSPP | 51.14450, 1.56688 | Fl(4) 15s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BOPA-LIGHTS-0030 | MPC | BOYSPP | 51.10190, 1.63745 | Fl(1) 2.5s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BOPA-LIGHTS-0014 | Ruytingen SW | BOYLAT | 51.07217, 1.76400 | Fl(3) 12s | vert | Dunkerque avant-port Ouest |  |  |  |
| BOPA-LITVES-0001 | Sandettie | LITVES | 51.15370, 1.78175 | None | rouge | Flandre (bancs, Zeebrugge) | 15 | NGA Pub 114 (août 2026), n° 8932 Le Sandettie Lightship, 51°09,4'N 001°47,1'E, Fl.W 5 s, portée 15 | 22 M (0 m, Fl 5s, Sandettie) |
| BOPA-LIGHTS-0035 |  | BOYSPP | 51.04267, 2.06600 | Fl(5) 20s | jaune | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0080 |  | BOYSPP | 51.04309, 2.14057 | F | orange | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0081 |  | BOYSPP | 51.04309, 2.14057 | F | blanc | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0044 | AP7 | BOYLAT | 51.03480, 2.16304 | Fl(2) 6s | vert | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0085 |  | BOYSPP | 51.06125, 2.16317 | Fl(5) 20s | jaune | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0043 | AP6 | BOYLAT | 51.03062, 2.16653 | Fl(3) 12s | vert | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0040 | BA3 | BOYLAT | 51.01757, 2.17022 | Q(1) 1s | vert | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0039 | BA1 | BOYLAT | 51.02132, 2.17053 | Fl(2) 6s | vert | Dunkerque avant-port Ouest |  |  | 5 M (113 m, Iso 4s) |
| BFLA-LIGHTS-0038 | AP5 | BOYLAT | 51.02777, 2.17223 | Fl(1) 4s | rouge | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0037 | AP4 | BOYLAT | 51.02990, 2.17303 | Fl(1) 4s | rouge | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0041 | BA2 | BOYLAT | 51.02217, 2.17445 | Fl(2) 6s | rouge | Dunkerque avant-port Ouest |  |  | 5 M (94 m, Iso 4s) |
| BFLA-LIGHTS-0036 | AP3 | BOYLAT | 51.03193, 2.17620 | Fl(1) 4s | rouge | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0042 |  | BOYLAT | 51.01923, 2.17975 | Q(1) 1s | rouge | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0022 | TM1 | BOYCAR | 51.03435, 2.18362 | Q(1) 1s | blanc | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0023 | TM3 | BOYCAR | 51.03650, 2.18808 | VQ(9) 10s | blanc | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0025 | TM5 | BOYCAR | 51.03908, 2.19038 | VQ(9) 10s | blanc | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0024 | TM4 | BOYCAR | 51.03723, 2.19143 | VQ(9) 10s | blanc | Dunkerque avant-port Ouest |  |  |  |
| BFLA-LIGHTS-0086 |  | BOYSPP | 51.06835, 2.30592 | Fl(5) 20s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0082 |  | BOYSPP | 51.06168, 2.33776 | Iso(1) 4s | blanc | Flandre (bancs, Zeebrugge) |  |  | 3 M (6 m, Iso 4s) |
| BFLA-LIGHTS-0083 |  | BOYSPP | 51.06168, 2.33776 | Iso(1) 4s | blanc | Flandre (bancs, Zeebrugge) |  |  | 3 M (6 m, Iso 4s) |
| BFLA-LIGHTS-0069 | CB11 | BOYSPP | 51.11817, 2.57433 | Mo(U) 15s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0070 | CB10 | BOYSPP | 51.11700, 2.57617 | Fl(U) 14s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0071 | CB09 | BOYSPP | 51.11617, 2.57700 | Fl(1) 14s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0068 | CB16 | BOYSPP | 51.11567, 2.57767 | Mo(U) 15s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0067 | CB17 | BOYSPP | 51.11633, 2.57933 | Mo(U) 15s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0063 | aKust13 | BOYSPP | 51.13833, 2.58033 | Fl(5) 20s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0064 | HD4 | BOYSPP | 51.13883, 2.58117 | Fl(1) 5s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0003 | Wk 1 | BOYCAR | 51.13833, 2.58400 | Q(1) 1s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0006 | DC1 | BOYCAR | 51.11883, 2.59200 | Q(1) 1s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0007 | ZB9-N | BOYCAR | 51.17650, 2.61300 | Q(1) 1s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0008 | ZB8-W | BOYCAR | 51.17000, 2.61750 | Q(9) 15s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0009 | ZB7-W | BOYCAR | 51.16350, 2.62200 | Q(9) 15s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0072 | ZBf | BOYSPP | 51.17417, 2.62250 | Fl(1) 6s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0073 | ZBe | BOYSPP | 51.16833, 2.62633 | Fl(1) 6s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0010 | ZB6-S | BOYCAR | 51.15667, 2.62650 | Q+LFl(6)(1) 15s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0074 | ZBd | BOYSPP | 51.16267, 2.63017 | Fl(1) 6s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0077 | ZBa | BOYSPP | 51.17667, 2.63200 | Fl(1) 6s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0076 | ZBb | BOYSPP | 51.17100, 2.63583 | Fl(1) 6s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0011 | ZB5-S | BOYCAR | 51.15983, 2.63783 | Q+LFl(6)(1) 15s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0075 | ZBc | BOYSPP | 51.16533, 2.63967 | Fl(1) 6s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0014 | ZB2-E | BOYCAR | 51.17617, 2.64017 | Q(3) 10s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0013 | ZB3-E | BOYCAR | 51.16967, 2.64450 | Q(3) 10s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0012 | ZB4-S | BOYCAR | 51.16317, 2.64900 | Q+LFl(6)(1) 15s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0004 | Wk 3 | BOYCAR | 51.15117, 2.66033 | Q+LFl(6)(1) 15s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0065 | aKust11 | BOYSPP | 51.16083, 2.69050 | Fl(5) 20s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0062 | HD12 | BOYSPP | 51.16050, 2.69133 | Fl(1) 5s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0066 | KYCN | BOYSPP | 51.16467, 2.71667 | Fl(1) 5s | jaune | Flandre (bancs, Zeebrugge) |  |  |  |
| BFLA-LIGHTS-0001 | DC1 | BOYCAR | 51.17133, 2.74867 | Q(1) 1s | blanc | Flandre (bancs, Zeebrugge) |  |  |  |

## Feux identifiés dans la Pub 114 sans portée imprimée

- BBHD-LIGHTS-0001 (CS2) : Pub 114 n° 1154, 50°39,0'N 000°32,7'E, Fl.Y 5 s, bouée spéciale ; colonne portée vide.
- BOPA-LIGHTS-0031 (CS4) : Pub 114 n° 1316, 51°08,5'N 001°34,0'E, Fl(4)Y 15 s, bouée spéciale (zone à éviter) ; colonne portée vide.
- BOPA-LIGHTS-0030 (MPC) : Pub 114 n° 1329 (NE Goodwin, cardinale E) donne un RACON « MPC » à 51°06,1'N 001°38,2'E ; aucun feu Fl 2,5 s listé.

## Écarts et remarques

- Sandettie : Pub 114 = 15 M ; OSM = 22 M. Pub 114 retenue. Greenwich : 15 M des deux côtés.
- A9, A14, A16, A17, A18, A20, A21, A22 (Le Havre / Antifer) : OSM donne 2 à 4 M, caractère concordant, à ≤ 150 m ; absents de la Pub 114 ; **non retenus** (valeur OSM seule). À voir côté `navigation` : le nœud est proche, l'appariement de VALNMR a peut-être échoué sur la distance.
- BA1, BA2 (Dunkerque) : OSM 5 M mais Iso 4 s contre Fl(2) 6 s dans le monde : nœuds différents, appariement douteux.

## Sans portée trouvée

109 objets : BHAG-LIGHTS-0009, BHAG-LIGHTS-0012, BHAG-LIGHTS-0017 (BN4), BHAG-LIGHTS-0016 (BN3), BHAG-LIGHTS-0015 (BN2), BHAG-LIGHTS-0014 (BN1), BLSU-LIGHTS-0001 (Owers), BLSU-LIGHTS-0002 (East Borough Head), BLSU-LIGHTS-0004 (Rustington Waverider), BLSU-LIGHTS-0005, BASE-LIGHTS-0081 (No5), BASE-LIGHTS-0079 (No3), BASE-LIGHTS-0082 (No6), BASE-LIGHTS-0080 (No4), BASE-LIGHTS-0078 (No2), BASE-LIGHTS-0093 (Houlographe), BFEC-LIGHTS-0002 (A8), BASE-LIGHTS-0020 (A9), BLSU-LIGHTS-0003 (CS1), BASE-LIGHTS-0098 (MO6), BASE-LIGHTS-0021 (A14), BASE-LIGHTS-0022 (A16), BHAS-LIGHTS-0001, BASE-LIGHTS-0094 (Dépôt de déblais), BASE-LIGHTS-0023 (A17), BASE-LIGHTS-0101 (GBR1), BASE-LIGHTS-0102 (GBR2), BASE-LIGHTS-0024 (A18), ANT-LIGHTS-0010 (A20), ANT-LIGHTS-0007 (A21), BHAS-LIGHTS-0004 (Seaford Waverider), ANT-LIGHTS-0008 (A22), ANT-LIGHTS-0011, BASE-LIGHTS-0012 (No26), BASE-LIGHTS-0067 (No25), BASE-LIGHTS-0069 (No28), BASE-LIGHTS-0068 (No27), BASE-LIGHTS-0071 (No30), BASE-LIGHTS-0070 (No29), BASE-LIGHTS-0072 (No32), BHAS-LIGHTS-0003 (Pevensey Bay Waverider), BHAS-LIGHTS-0002, BASE-LIGHTS-0073 (No34), BASE-LIGHTS-0085 (Tancarville), BASE-LIGHTS-0074 (R1), BASE-LIGHTS-0075 (R3), BSAV-LIGHTS-0001 (R7), BSAV-LIGHTS-0002 (R9), BSAV-LIGHTS-0003 (Quillebeuf), BBHD-LIGHTS-0001 (CS2), BSAV-LIGHTS-0004 (Petiville), BSAV-LIGHTS-0005 (Vieux Port Nord), BSAV-LIGHTS-0006 (VNAV), BSAV-LIGHTS-0007 (VNAM), BDIE-LIGHTS-0002 (DI), BDIE-LIGHTS-0004 (Penly 2), BDIE-LIGHTS-0010, BOPA-LIGHTS-0002 (SW Goodwin), BOPA-LIGHTS-0031 (CS4), BOPA-LIGHTS-0030 (MPC), BOPA-LIGHTS-0014 (Ruytingen SW), BOPA-LIGHTS-0035, BFLA-LIGHTS-0080, BFLA-LIGHTS-0081, BFLA-LIGHTS-0044 (AP7), BFLA-LIGHTS-0085, BFLA-LIGHTS-0043 (AP6), BFLA-LIGHTS-0040 (BA3), BFLA-LIGHTS-0039 (BA1), BFLA-LIGHTS-0038 (AP5), BFLA-LIGHTS-0037 (AP4), BFLA-LIGHTS-0041 (BA2), BFLA-LIGHTS-0036 (AP3), BFLA-LIGHTS-0042, BFLA-LIGHTS-0022 (TM1), BFLA-LIGHTS-0023 (TM3), BFLA-LIGHTS-0025 (TM5), BFLA-LIGHTS-0024 (TM4), BFLA-LIGHTS-0086, BFLA-LIGHTS-0082, BFLA-LIGHTS-0083, BFLA-LIGHTS-0069 (CB11), BFLA-LIGHTS-0070 (CB10), BFLA-LIGHTS-0071 (CB09), BFLA-LIGHTS-0068 (CB16), BFLA-LIGHTS-0067 (CB17), BFLA-LIGHTS-0063 (aKust13), BFLA-LIGHTS-0064 (HD4), BFLA-LIGHTS-0003 (Wk 1), BFLA-LIGHTS-0006 (DC1), BFLA-LIGHTS-0007 (ZB9-N), BFLA-LIGHTS-0008 (ZB8-W), BFLA-LIGHTS-0009 (ZB7-W), BFLA-LIGHTS-0072 (ZBf), BFLA-LIGHTS-0073 (ZBe), BFLA-LIGHTS-0010 (ZB6-S), BFLA-LIGHTS-0074 (ZBd), BFLA-LIGHTS-0077 (ZBa), BFLA-LIGHTS-0076 (ZBb), BFLA-LIGHTS-0011 (ZB5-S), BFLA-LIGHTS-0075 (ZBc), BFLA-LIGHTS-0014 (ZB2-E), BFLA-LIGHTS-0013 (ZB3-E), BFLA-LIGHTS-0012 (ZB4-S), BFLA-LIGHTS-0004 (Wk 3), BFLA-LIGHTS-0065 (aKust11), BFLA-LIGHTS-0062 (HD12), BFLA-LIGHTS-0066 (KYCN), BFLA-LIGHTS-0001 (DC1).

Par zone : Flandre (bancs, Zeebrugge) 34, Seine (estuaire et fleuve) 18, Dunkerque avant-port Ouest 18, Sussex / Kent (Angleterre) 10, Le Havre / baie de Seine 10, Le Havre / Antifer (approches) 10, Cherbourg 6, Manche Est (Dieppe, Penly) 2, Pas de Calais / Goodwin 1.

## Ce qui manque faute d'accès

- Livre des feux du SHOM, volume A : seule source des bouées de chenal du Havre, de la Seine, de Dunkerque, de Cherbourg ; compte exigé.
- Admiralty List of Lights (UKHO) pour les bouées anglaises : payant.
- Décisions DIRM en PDF : 403 ; elles portent les portées des bouées spéciales et de mesure (GBR1, GBR2, Dépôt de déblais, houlographes) : à ouvrir dans un navigateur par ETDEL.
- Waveriders anglais (Rustington, Seaford, Pevensey) : aucune portée publique trouvée ; les bouées françaises équivalentes vont de 1 à 4 M selon la décision, pas de valeur par défaut déduite.

## Références

Documents utilisés :
- NGA, Pub. 114 List of Lights, British Isles, English Channel and North Sea, août 2026 (`Monde\sources\telechargements\msi_nga\NGA_LoL_Pub114.pdf`) : n° 1128, 1154, 1316, 1329, 8932.
- DIRM MEMN, décision 2024-76-0008 (SCENES) : https://www.dirm.memn.developpement-durable.gouv.fr/IMG/pdf/2024-76-0008_-_decision_avec_annexe_-_visa_pat.pdf (non ouvert, résumé de recherche).
- OpenStreetMap, instantané Overpass local (`Monde\sources\telechargements\osm_overpass_manche`, `osm_overpass_etendue`).
- Grand Port Maritime de Dunkerque, Guide portuaire 2026, https://www.dunkerque-port.fr/wp-content/uploads/2026/04/Guide-portuaire.pdf (aucune portée de bouée).
Documents utiles :
- `docs/30_monde.md` § 7.4.2 ; SHOM, Livre des feux vol. A (compte) ; UKHO, Admiralty List of Lights ; Trinity House, notices to mariners.
