<!-- ETDEL © 2026 — journal monde_cote_chenal_honfleur (diagnostic, lecture seule) -->
# SES-DRGARE-0005 : cote du chenal dans le monde fusionné (fusion_seine d3ca289)

- **Cote jugée** : DRVAL1 = 5,8 m au maître, pas 6,3. `fonds.py:391-396` la prend à la moindre des sondes de l'étendue (`sondes_dans_dragues`). Cote = −4,79 − 5,8 = −10,59 m NM.
- **Q1, pire maille** : Lambert Manche 612 997,5 / 465 577,5, niveau 15, devant Honfleur ; −13,97 m, soit 3,38 m **plus profond** que la cote. C'est une fosse sondée, gardée par la décision du chenal de la Seine (`docs/30_monde.md:314`).
- **Q3, étendue** : 34 295 mailles sur l'emprise, dont 20 046 jugées (au niveau 15 ; les 14 249 autres sont au 13, non jugées). Toutes les 20 046 sont hors tolérance, sur 0,50 km² (612 637 à 616 757 E ; 465 467 à 465 802 N).
- **Écart** (grille − cote) : de −0,12 à −3,38 m ; 410 mailles à moins de 0,5 m, 16 940 de 0,5 à 1 m, 2 688 de 1 à 3 m, 8 au-delà de 3 m. Aucune maille moins profonde que la cote.
- **Sens** : la grille est toujours plus profonde que la cote, sur toute l'emprise. C'est le côté sûr : la carte promet au moins 5,8 m et la physique donne plus.
- **Q2, source** : le MNT du maître seine_estuaire. Les 20 046 mailles sont égales au MNT maître au bit près, toutes dans son contour. Le contour de la base (rang 1) les couvre aussi, sans y répondre.
- **Q4, fusion ou branche** : déjà dans chantier/seine (f10c570). Le `mnt_maitre.tif` est identique (SHA-256 1B167DEF…) et la branche seine n'a jamais passé la recette sur l'estuaire : aucun `journal_ecarts.csv` dans `chantiers\seine\build`. Hors monde, `quinze()` vaut vrai partout (`recette.py:494-497`) : ce contrôle y aurait échoué aussi, sur 0004 et 0005. La voie ouest, la marée et les rangs ne sont pas en cause.
- **Défaut latent sur 0004** (DRVAL1 6,1) : 73 741 mailles, toutes au niveau 13, donc non jugées. Leur MNT est de 0,08 à 2,97 m plus profond que la cote : 0004 échouera dès qu'un 15 la couvrira.
- **0006** (6,4) : à plat dans le MNT, 10 225 mailles au 15, toutes conformes.
- **Q5, case de la cause : outil**, la recette. `recette.py:1157-1168` exige le fond dragué à plat (|écart| ≤ 5 cm, ancienne règle du § 7.6.4 `docs/30_monde.md:312`). Depuis la décision d'ETDEL du 19/11/2026 (gel 2), dans un chenal à `sondes_dans_dragues` les sondes priment : fosses gardées, et DRVAL1 = moindre profondeur. Le maître suit cette décision et passe son propre contrôle unilatéral (`fonds.py:670-674`, « aucune maille au-dessus de sa cote »). Ni le maître, ni l'ordre des rangs, ni un recouvrement de fenêtre.
- **Q6, correction proposée** (périmètre monde_recette, aucun seuil relevé) : dans `recette.py:1159-1168`, pour un DRGARE d'une fiche à `[fonds].sondes_dans_dragues`, juger un seul côté, comme `fonds.py:672` : aucune maille moins profonde que la cote de plus de TOL. Les autres fonds dragués et les plates-formes restent jugés à plat. Il faut aussi accorder `docs/30_monde.md:312` à la ligne 314 : « à plat, sauf chenal à sondes : DRVAL1 = moindre profondeur ». L'édition de la doc revient à l'agent principal.
- **Octets** : seules les sorties de la recette changent (`build\recette\manche\journal_ecarts.csv` et le rapport de recette). Ni maître, ni MNT, ni tuile, ni cellule, ni gel.
- **Méthode** : deux scripts en lecture seule, dans le dossier temporaire de session, sur `build\monde` via `recette.altitude_monde`. Rien n'a été écrit dans `build\`.

## Références
Documents utilisés : `docs/30_monde.md` § 7.6.4 (l. 309-316) ; `chantiers\fusion_seine\outils\monde_recette\recette.py` (l. 469-497, 1157-1168, 2183-2205) ; `chantiers\fusion_seine\outils\monde_s57\fonds.py` (l. 382-403, 670-674) ; `chantiers\fusion_seine\config\zones\seine_estuaire.toml` (l. 1211-1289) ; `build\recette\manche\journal_ecarts.csv`.
Documents utiles : `.claude\taches\journal\monde_seine_reprise_fonds.md` (décision du chenal) ; S-57 Appendix A, DRGARE / DRVAL1 (moindre profondeur).
