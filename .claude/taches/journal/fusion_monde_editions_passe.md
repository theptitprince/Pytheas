<!-- ETDEL © 2026 — journal de l'agent monde_s57, tâche fusion_monde : passe des éditions du 10/12/2026 -->
# fusion_monde, passe des éditions du 10/12/2026 : réexport de `build\enc`

Chantier `chantiers\fusion_monde`, tête d9c87e5. Aucun maître, fiche, code, dérivé, grille ni `build\monde` touché ; aucun commit.

## Verdict
- Les 4 contrôles sont conformes : 24 cellules à EDTN de E + 1, UPDN 0, ISDT 20261210 ; 16 cellules aux octets de E ; 4 neuves à EDTN 1 ; aucune disparue, aucune autre neuve.
- Deux passes propres : octets identiques (empreinte globale ci-dessous). Aucune cellule hors des 24 ne diffère de E.

## Commandes
Depuis `Pytheas\monde_production`, `SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde`, `PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas`, `PYTHONIOENCODING=utf-8` :
`.venv\Scripts\python.exe -m outils.monde_s57.exporteur --zone <maître>` pour chacun des 41 maîtres de `config\monde.toml` ayant une table `[s57]` (pas d'option « tout le monde » ; base_auge, base_risle, base_saint_lo, base_douve n'ont pas de cellule), l'un après l'autre, dans l'ordre : base, le_havre, port_2000, seine_estuaire, base_fecamp, base_dieppe, base_seine_aval, base_bessin, base_caen, base_large_barfleur, base_val_de_saire, base_large_cosqueville, base_large_caux, base_mers, base_large_dieppe, base_baie_somme, base_beachy_head, base_large_havre, base_large_sussex, base_large_berck, base_large_neville, base_large_wight, base_large_hurd, base_wight, base_poole, base_solent, base_southampton, base_flandre, base_opale, base_opale_sud, base_hague, base_large_hague, base_hastings, base_douvres, base_brighton, antifer, havre_bassins, seine_aval. Les 41 sorties : code retour 0, contrôles de fin (§ 7.10.1) passés. Lecture : `pytheas.outils.lecteur_s57` ; empreinte : SHA-256 de chaque fichier de `build\enc\ENC_ROOT` (44 cellules + CATALOG.031), global = SHA-256 de la suite « nom + SHA » en ordre alphabétique.

## Durées
Passe 1 : 1083 s ; passe 2 : 1085 s (≈ 18 min chacune ; base 79 s, base_dieppe 120 s, base_bessin 104 s, base_large_barfleur 82 s, les autres de 9 à 85 s).

## Empreinte
Les deux passes : `e8787b2416bac1bef699f92516da2667d401e74a340e33f3f984e309fb34c25b`. Après la passe 2, `build\enc\ENC_ROOT` porte ces octets. SHA par fichier :

```
CATALOG.031 fa0be009435f6add4772d27ceb416f32fe3aba2365603a054bb9c289a2301217
XX3BEACH.000 72b258110b505648af7f304e4c6643e5a935a41bc4b768d59b336bf14532fe7a
XX3BESIN.000 031b9380589da5e490f31d5ec24a8efb6cbdeec6b9e2f23edda5cc316c0bb00e
XX3BRIGH.000 d1af671d7686b9555e060458553284e2b7f63f36f3bf38fd2a885876b0384a0c
XX3BSOMM.000 55f2df9817c07aaf4ae00d6a17282ed4c2a7fe37bbb0b375d75447898d846906
XX3DIEPP.000 0f187a9667e9ef68c7301aec2cebfd05ada9a8e78f988f1e525bc627de7af683
XX3DOVER.000 b25a214404f3eb04ed6c8d36586493c556e2c992dc9194df1c199a18983aa7db
XX3FECAM.000 15f6c78dd808faa3a4069cb99850b13f1ff89fbfe1b8fd4171503225b441a087
XX3FLAND.000 53499b05043aec6c06cff860344c0410fac854f1c9379a37735e2fc0214b3280
XX3HAGUE.000 14c60c746ce15044d4ee13f36eb98d15d18d306ebab3f2be9c879b232aa6283a
XX3HASTI.000 ef15052a2a5c931130dae274bc1918c71eb193db030d5b54e13bd67ac6a208a2
XX3LBARF.000 6c3a105f192af41fbec6ea51885840b41abd6cc2e8c1a9f5f1dfd0d9ed18ad2b
XX3LBERK.000 07d05abe722d212cbb640b01a21cbde6fe0b19a8afe67cf6b36238220d1e5917
XX3LCAUX.000 6f77ea6b7031c9aed7102a8c3812f4dd6b1d6f2be465bdcc5a6b7c37fe3ac38e
XX3LCOSQ.000 30a142def13bb23550ed5777e459be8a97d539164203357f3c452f67b01fe51f
XX3LDIEP.000 e88be12c1339d3f676c6a4d8593d03272d1abf92a4010e2eec1fdef81628fda5
XX3LHAGU.000 521c75069ce4787697e3ab4b89f52c19890fe5e06e32231142185584e61ff07a
XX3LHAVR.000 a096ce6c2bddbc18a9107d79b80e5a1cae2131ffb9bd8dec2a563865e757c13c
XX3LHURD.000 08168f2f4c9efdf11a4c334513241b1b26f6ef825ac0b88ea0f9a5ac5d9d5132
XX3LNEVI.000 722b6a56aeff398e883df2b161534bbe7f2e89255a4f0d155a3cadba41ee1425
XX3LSUSX.000 013c01fd7e61c80c7cdfe5e47187f7c91b9446d1aaad5627b4a5ba404e9f0684
XX3LWIGH.000 4be753f0807335f3a83d7029123eb9c31e4f42b987464cb846857a04ad4c4a13
XX3MERSB.000 3c4c08235eea71068c003a2ccf0434484b7fa01c25e571a570832d9c4a6e097a
XX3OPALE.000 8c6de3a195f68736238ca686aa180701aafa2cc2558b1123e900b911e7ba12ca
XX3OPSUD.000 2650c2184759983f02355a2611e53a72a0c96ec48fe8ae7c8d566e30ecf167c3
XX3PCAEN.000 97c50526af457ae858aa48ca0828b268b03e48fce4ca2888cf0cfcb0c9c06c9e
XX3POOLE.000 1b08f323fe5987f1d4a7c5e5da7b69e1d0e756f0350f1ec42214073bd450de8f
XX3SAVAL.000 1ad9920574d33b41ce81cb4601b0b1d9ef2ba61fa84574c26f4f641585b73718
XX3SEINE.000 ffdec2e26e66df9f5b0f41140ae5914f5a04faf5afd7c9854ca287210878dea5
XX3SOLNT.000 1abd6ee5dfe75cd77229d210f55eceefce346f69ca139289a29a43847c524a79
XX3SOUTH.000 5f880a0977f657b96cbb30399dc812b59ff57cabf2c5b21f54d1dd5be441b694
XX3VSAIR.000 82496a92d0b5100cff542786cf0bd9e009798ae0d1895a301df66cddd9f4ff46
XX3WIGHT.000 860c247694acc16bcfc385a58071ff8ad046dd8980a8f04a7bdffa4ca5714609
XX4ANAPP.000 c1a74e0fb48dd43a6c19b3463bfecea68bae01d3e85d0968e818a47b56114baf
XX4HBAPP.000 b2708249aa089aff067422c3c1f8e647cbe601a7d2c3099dad9f1a7148ffbd67
XX4LHAPP.000 76ce28a2003c1df116133ca92848273c9598c06a6c5e9464b16a4a4fa5cc4ebb
XX4P2APP.000 13dc52a0c48d02a720eab2ed1bb75a2e6c49c5732980848c9000d26d05f6aad3
XX4RPAPP.000 48eb8c5d35b59e1daf08c46136375d2cadc3150d0f3858086ecdf5147af50d2d
XX4SEAPP.000 ae970f650884354d4d5dd623104191ab12e616778c6fd247fdce513a04166206
XX5ANTIF.000 0d5267d7e16bc979b65c1c511736b899d0a54cb547c410c340c3d3b2ff769ed3
XX5LEHAV.000 073cd3d1246f574ff653fdfb3392f654b55313a26a8ebdcbd7fd7070e0bf7182
XX5LHBAF.000 0b24812fdd2bf80c2a9cb4e7244041cdf1c12042f226cb4ad728b9676be9071b
XX5P2000.000 e04e219968fd0d644d6c5781ba1575943795a43559dc14cf9b3a3a7a4c48992e
XX5RADPJ.000 1d15098dd4a2bdc895104f7de6bc66bdad3f29855292b0f4f9f268a9207ec187
XX5SESTU.000 ca98c06d1d2d55889cfd90f177639e7040222a3e2f7b07dc62e80f0f98fcc5e8
GLOBAL e8787b2416bac1bef699f92516da2667d401e74a340e33f3f984e309fb34c25b
```

## Tableau des 44 cellules (EDTN, UPDN, ISDT ; E = `build\sauvegardes\E_0fc43c5735c4\enc\ENC_ROOT`, dont les rangs de maîtres sont inchangés : comparaison directe, FIDN identiques)
| Cellule | Classe | E (EDTN / ISDT) | Tête (EDTN / UPDN / ISDT) | Verdict |
|---|---|---|---|---|
| XX?ANAPP | 1 des 24 | 2 / 20261124 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?ANTIF | 1 des 24 | 2 / 20261124 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?BEACH | des 16 | 3 / 20261201 | 3 / 0 / 20261201 | OK : aux octets de E |
| XX?BESIN | 1 des 24 | 5 / 20261126 | 6 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?BRIGH | 1 des 24 | 2 / 20261201 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?BSOMM | des 16 | 3 / 20261126 | 3 / 0 / 20261126 | OK : aux octets de E |
| XX?DIEPP | 1 des 24 | 3 / 20261126 | 4 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?DOVER | 1 des 24 | 2 / 20261201 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?FECAM | des 16 | 3 / 20261126 | 3 / 0 / 20261126 | OK : aux octets de E |
| XX?FLAND | 1 des 24 | 2 / 20261126 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?HAGUE | 1 des 24 | 3 / 20261126 | 4 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?HASTI | des 16 | 3 / 20261201 | 3 / 0 / 20261201 | OK : aux octets de E |
| XX?HBAPP | des 16 | 1 / 20261124 | 1 / 0 / 20261124 | OK : aux octets de E |
| XX?LBARF | des 16 | 3 / 20261126 | 3 / 0 / 20261126 | OK : aux octets de E |
| XX?LBERK | des 16 | 3 / 20261126 | 3 / 0 / 20261126 | OK : aux octets de E |
| XX?LCAUX | des 16 | 2 / 20261124 | 2 / 0 / 20261124 | OK : aux octets de E |
| XX?LCOSQ | des 16 | 2 / 20261124 | 2 / 0 / 20261124 | OK : aux octets de E |
| XX?LDIEP | 1 des 24 | 2 / 20261124 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?LEHAV | 1 des 24 | 6 / 20261128 | 7 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?LHAGU | des 16 | 2 / 20261124 | 2 / 0 / 20261124 | OK : aux octets de E |
| XX?LHAPP | 1 des 24 | 6 / 20261128 | 7 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?LHAVR | des 16 | 2 / 20261124 | 2 / 0 / 20261124 | OK : aux octets de E |
| XX?LHBAF | des 16 | 1 / 20261124 | 1 / 0 / 20261124 | OK : aux octets de E |
| XX?LHURD | des 16 | 1 / 20261125 | 1 / 0 / 20261125 | OK : aux octets de E |
| XX?LNEVI | des 16 | 2 / 20261124 | 2 / 0 / 20261124 | OK : aux octets de E |
| XX?LSUSX | des 16 | 3 / 20261126 | 3 / 0 / 20261126 | OK : aux octets de E |
| XX?LWIGH | des 16 | 2 / 20261124 | 2 / 0 / 20261124 | OK : aux octets de E |
| XX?MERSB | 1 des 24 | 1 / 20261122 | 2 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?OPALE | 1 des 24 | 2 / 20261129 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?OPSUD | 1 des 24 | 2 / 20261126 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?P2000 | 1 des 24 | 6 / 20261128 | 7 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?P2APP | 1 des 24 | 6 / 20261128 | 7 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?PCAEN | 1 des 24 | 2 / 20261121 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?POOLE | neuve | - | 1 / 0 / 20261127 | OK : EDTN 1 |
| XX?RADPJ | neuve | - | 1 / 0 / 20261125 | OK : EDTN 1 |
| XX?RPAPP | neuve | - | 1 / 0 / 20261125 | OK : EDTN 1 |
| XX?SAVAL | 1 des 24 | 2 / 20261126 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?SEAPP | 1 des 24 | 1 / 20261115 | 2 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?SEINE | 1 des 24 | 12 / 20261201 | 13 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?SESTU | 1 des 24 | 1 / 20261115 | 2 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?SOLNT | 1 des 24 | 2 / 20261201 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?SOUTH | neuve | - | 1 / 0 / 20261130 | OK : EDTN 1 |
| XX?VSAIR | 1 des 24 | 3 / 20261126 | 4 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |
| XX?WIGHT | 1 des 24 | 2 / 20261201 | 3 / 0 / 20261210 | OK : EDTN E+1, UPDN 0, ISDT 20261210 |

(XX? : bande 3, 4 ou 5 devant le nom court, voir la liste des fichiers ci-dessus ; CATALOG.031 change, normalement, avec les nouvelles cellules.)

## Non vérifié
- Seules les cellules sont contrôlées ici : ni `paquet._controler_a_l_edition`, ni `build\monde`, ni la recette ne sont rejoués (ils relèvent de l'autre agent et de l'orchestrateur).
- Le contenu des 24 cellules d'édition suivante n'est pas rediffusé objet par objet contre E ici (seuls EDTN, UPDN, ISDT sont lus) ; l'attribution des changements est celle de `fusion_monde_editions.md`.
- Premier lancement de la passe 1 : deux chaînes ont d'abord tourné par erreur en même temps sur `build\enc` (lancements ratés de mon script) ; leurs sorties ont été écartées et les deux passes ci-dessus refaites seules, après nettoyage des fichiers parasites que ces chaînes avaient laissés dans `monde_production` (p1.txt, p2.txt, journaux p*_*.log, non suivis par git).

## Références
Documents utilisés : `docs/00_cadre.md`, `docs/30_monde.md` (§ 7.8.3, § 7.11.3), `.claude\taches\journal\fusion_monde_editions.md`, `config\monde.toml`, fiches `config\zones\*.toml`, docstring de `outils\monde_s57\exporteur.py`.
Documents utiles : `Pytheas\pytheas\outils\lecteur_s57.py`, `.claude\taches\journal\fusion_monde_derives.md`.
