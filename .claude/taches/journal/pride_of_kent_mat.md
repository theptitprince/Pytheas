# Rapport — navires : mât arrière du Pride of Kent sorti de la cheminée (10/11/2026)

1. **Cause** : la règle de l'import était en cause. `tetes_annexe_1` recule le feu arrière à x_av − L/2 = −28,05 m (3 a) sans regarder le modèle. À cette abscisse, la cheminée est un carter ouvert par le haut (x −35 à −14 m, tuyaux jusqu'à 42,71 m). `sous()` trouvait le fond du carter (23,63 m) : mât de 18,9 m dans la cheminée, feu à 42,5 m, sous le haut des tuyaux. La tête « arrière » du modèle (−18 ; 42,5) est d'ailleurs le haut d'un tuyau.
2. **`pytheas/outils/importer_modele.py`** (`reperer_points`, seul fichier de code modifié) : un mât arrière ajouté recule par pas de 0,5 m jusqu'à ce que rien du modèle ne dépasse son pied de plus de `CAMBRURE_PONT` (1 m) à moins de `DEGAGEMENT_MAT` (2 m) de son axe. Son feu monte ensuite à `DEGAGEMENT_FEU` (0,5 m) au-dessus du volume contigu qui le précède (annexe I 2 f i : au-dessus et dégagé de toute obstruction). Les trois constantes sont marquées ESTIME. Reculer garde 3 a, monter garde 2 a ii. `feux_sur_mats` est maintenant calculé après ce réglage, si bien que la colonne suit le mât. Aucun changement à la recette `[modele_3d]`.
3. **Résultat** : feu arrière à x = −38,05 m, z = 43,21 m. Mât de 15,9 m (côté 0,53 m) sur le pont derrière la cheminée (27,27 m), à 4 m du carter.

| Règle (RIPAM, annexe I) | Avant | Après |
|---|---|---|
| 2 a i : feu avant ≥ coque + 12 m (10 + 12 = 22) | 37,5 : oui | 37,5 : oui (inchangé) |
| 2 a ii : feu arrière ≥ avant + 4,5 m | 42,5 − 37,5 = 5,0 : oui | 43,21 − 37,5 = 5,71 : oui |
| 3 a : écart horizontal ≥ L/2 = 89,85 m | 89,85 : oui (juste) | 99,85 : oui |
| 3 a : feu avant ≤ L/4 = 44,9 m de l'étrave | 28,05 : oui | 28,05 : oui |
| 2 f i : au-dessus et dégagé des obstructions | dans le carter, 0,2 m sous les tuyaux : **NON** | 0,5 m au-dessus de la cheminée, rien à 2 m autour du mât : oui |
| 2 i ii : colonne, feu bas ≥ coque + 4 m (14) | rouge_4 à 34,5 : oui | 35,21 : oui |
| 2 g : feux de côté ≤ ¾ du feu avant (30,6) | 23,93 : oui | 23,93 : oui (inchangé) |

4. **Vue depuis la passerelle** : le mât reste derrière la cheminée. Sur l'axe, le rayon allant des yeux (x 61,8 m) au haut de la cheminée passe à 46,7 m au droit du mât, au-dessus de son feu (43,2 m). Le mât est donc masqué depuis la timonerie, comme avant. Rien de nouveau dans le champ des vitres avant : la capture de la passerelle est identique à l'ancienne.
5. **Les 11 autres modèles** : réimportés dans un dossier temporaire. Leurs manifestes sont identiques, hors date et durées : 1 identique à la lettre, 10 dont seule la clé `etapes` diffère. Sur le K et le chalutier de 20 m, j'ai vérifié que cette différence n'est que la durée de décimation. Pour les 8 autres, je ne l'ai pas regardé ligne par ligne. Sur le K, la règle ne s'applique pas : son mât est déjà sur un pont dégagé (24,49 m tout autour).
6. **Réimport et sorties** : `importer_modele --fiches ferry_pride_of_kent` (3 min 35 s, aucune alerte) ; `vitrine --vues --navire ferry_pride_of_kent` (rc 0). Le fardage mesuré a changé, donc `estimer_navire ferry_pride_of_kent` a réécrit la fiche physique (A_L 4814,0 → 4821,4 m² ; A_OD 3072,0 → 3079,5 m² ; C 1,135 → 1,073 ; H_C 15,445 → 15,476) ; une seconde passe donne la même fiche. Fiche PDF refaite après ce changement (4 pages, 512 s).
7. **Captures** : les trois images `captures\navires_feux\ferry_pride_of_kent_{profil_jour,profil_nuit,passerelle}.png` sont refaites et je les ai regardées. Sur le profil de jour, le mât est blanc, derrière la cheminée, et son feu passe juste au-dessus des tuyaux. Sur le profil de nuit, le feu arrière est bien séparé, au-dessus et en arrière de l'avant. La capture de la passerelle a été faite avec un serveur réel, `--port-tcp 0`, sur la zone d'essai : chenal, navire stoppé (pas nul), 21/06 11 h UTC, `--role vue3d --navire propre --champ 75`.
8. **Tests** : `pytest tests/navires -q -m "not lent"` donne 457 passés et 3 xfail. Avant la réestimation, un échec attendu : `test_estimation_regeneree_a_l_identique[ferry_pride_of_kent]`, à cause du fardage.
9. **Hors périmètre** (je ne touche pas à `docs/`) : le § 8.7 de `docs/40_navires.md` pourrait citer la règle 2 f i et le dégagement d'un mât ajouté (2 m, ESTIME).
10. **Doutes et non vérifié** :
    - Les trois marges sont estimées, pas sourcées.
    - Le feu dépasse la cheminée de 0,5 m seulement. Vu de l'avant, la tête du mât de la timonerie du modèle (48,9 m à x ≈ 37 m) reste plus haute que lui, comme sur le modèle d'origine.
    - Le masquage depuis les ailerons n'a pas été calculé.
    - Je n'ai pas ouvert la fiche PDF pour la regarder ; elle reprend `vue_profil.png`, qui est vérifiée.
    - Aucun commit.

## Références
- Documents utilisés : `.claude/taches/pride_of_kent_mat.md`, `brief_corrections.md`, `journal/navires_feux_reimport.md`, `journal/navires_vues.md` ; `docs/40_navires.md` § 8.7 ; RIPAM (COLREG 1972), annexe I § 2 a, 2 f, 2 g, 2 i, 3 a ; `navires/ferry_pride_of_kent/manifeste.json`.
- Documents utiles : OMI, recueil des amendements au COLREG ; `docs/50_postes.md` § 11.2.
