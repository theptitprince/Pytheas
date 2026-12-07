Rapport — E4-10 en navire libre et essais de spirale (agent validation, 11/11/2026)

1. **Fichiers**
   - `pytheas/banc_essais/essais_j4.py` : `essai_E4_10_avant_arriere` réécrit selon le § 5.13. Le cas à 0 nœud, le cas à 24 nœuds imposés, la vitesse du pas de 10 à 90 % et le pas nul comme critère sont retirés. Titre et source du catalogue mis à jour.
   - `references.py` :
     - E4_10_BUTEE_A_BUTEE_S passe de 23 à 28,5 s (§ 5.13 ; 2 × 1,1399 / 0,08 = 28,5 s).
     - Ajouts : FRACTION_BUTEE 0,995, E4_10_ETABLISSEMENT_S 900 s, E4_10_DUREE_S 120 s (ESTIME du banc).
     - Écart consigné « E4-10 regime » (89,3 %) retiré. E4_10_VITESSE_PAS retiré (plus employé).
     - Commentaire de E4_10_VITESSE_EN_ROUTE_NOEUDS : il ne sert plus qu'à la décharge normale, dans l'essai des modes.
   - `spirale.py` (nouveau) : groupe « spirale », pour tous les navires joués (`navire_joue`, KVLCC2 compris). Il contient la spirale directe, la spirale inverse, le critère, le tracé r′(δ) et les références.
   - `__main__.py` et `rapport_complet.py` : groupe branché (`--essais spirale`, `--complet`), tracé « spirale », références au rapport.
   - `tests/banc/test_spirale.py` (+ `__init__.py`) : largeur admise et lecture des deux spirales sur des courbes construites à la main, 8 tests.
2. **E4-10, méthode** : navire libre, machine du navire, mode manœuvre.
   - Départ du point d'autopropulsion à 22,4 nœuds, puis levier +100 % tenu 15 min, puis −100 % (pas −1,0 × P_D_max, § 5.4).
   - Critères :
     - temps jusqu'au pas ≤ −0,995 × P_D_max : 28,5 s ±10 % ;
     - régime tenu de 90 à 110 % du nominal (IACS UR M3 pris comme cible, valeur déjà au banc).
   - Relevés : vitesse établie, pas à l'ordre, pas le plus en arrière atteint et son instant, pas nul, vitesse finale.
3. **Spirales, méthode** (MSC/Circ.1053, appendice 4, lue dans le texte) : conditions du banc J1 (eau profonde, calme, régime ou pas constant du point d'autopropulsion, 3DDL).
   - **Directe** (§ 2.1.6) :
     - barre +15°, puis paliers jusqu'à −15° et retour, au pas de 5°, resserré à 0,5° de −3 à +3° ;
     - chaque palier tenu jusqu'à ce que r varie de moins de 0,1 °/min sur 60 s, 30 min au plus (seuil ESTIME du banc) ;
     - largeur de boucle : écart entre les barres où r change de signe à la descente et à la montée, interpolé entre paliers.
   - **Inverse** (§ 2.2) :
     - un pilote PI sur r (autopilote admis au § 2.2.2 ; gains ESTIME) tient 15 vitesses de giration visées, entre ± la giration à 15° ;
     - barre moyenne de la dernière minute ; largeur de boucle : plus grande baisse de la barre quand r croît.
   - **Critère commun** : largeur mesurée ≤ largeur admise (§ 2.3.1 : 0° si L/V < 9 s ; −3 + (L/V)/3 ; 12° au-delà de 45 s). Il s'applique aux navires de 100 m et plus ; en dessous, la valeur est un repère, au rapport « relevé ».
   - r′ = r·L/U, U vitesse du palier (§ 1.2.2.7).
   - MSC.137(76) : seul le renvoi aux essais additionnels en cas d'instabilité est cité (app. 4 § 1.1). Je n'ai pas pu lire le texte de la résolution au paragraphe près.
4. **Résultats E4-10** (E-Flexer) :
   - En avant toute établi : 23,06 nœuds, pas +0,986.
   - Butée arrière **non atteinte** : pas le plus en arrière −0,707 à 59,6 s, −0,668 à 120 s. Pas nul à 14,1 s.
   - Régime de 98,2 à 103,2 % : tenu.
5. **Résultats des spirales** : largeur directe / inverse, largeur admise.

   | Navire | Directe | Inverse | Admise |
   |---|---|---|---|
   | kvlcc2 | 1,3° | 1,0° | 10,4° |
   | petrolier_vlcc | 1,3° | 1,1° | 9,8° |
   | petrolier_panamax | 0,6° | 0,3° | 7,8° |
   | conteneurs_cma_cgm_marco_polo | 1,3° | 1,0° | 6,8° |
   | conteneurs_blandine_delmas | 0,8° | 0,8° | 5,1° |
   | conteneurs_elance | 0,1° | 0° | 4,5° |
   | transporteur_voitures_k | 1,3° | 1,1° | 3,5° |
   | ferry_eflexer | 0° | 0° | 2,9° |
   | ferry_cote_d_opale | 0° | 0° | 2,9° |
   | ferry_pride_of_kent | 0° | 0° | 2,2° |
   | ferry_barfleur | 0° | 0° | 1,9° |
   | roulier_coraggio | 0° | 0° | 1,8° |
   | ferry_hiroshima | 0° | 0° | 1,2° |
   | 3 chalutiers | 0° | 0° | 0° (repère, Lpp < 100 m) |

   - Tous conformes.
   - Instables, boucle étroite : le KVLCC2 (giration résiduelle barre 0 : +3,1 / −9,9 °/min), les gros deux-temps et le transporteur de voitures (+3,0 / −26,2 °/min).
   - Les navires bi-hélice sont stables.
   - Paliers non établis : 2 à 3 sur 15 de la spirale inverse aux grandes girations visées, et 1 sur 41 de la directe pour les deux pétroliers. Ils sont relevés, sans verdict.
6. **Bancs complets, avant (`%TEMP%\verif_banc`) → après (`%TEMP%\banc_apres`)** :
   - KVLCC2 : 117 → 127 mesures, 82 → 84 conformes, 6 écarts consignés, 0 → 0 NON CONFORME.
   - E-Flexer : 107 → 114 mesures, 81 → 78 conformes, 1 → 0 écart consigné, 2 → 1 NON CONFORME.
   - Hors E4-10 et spirales, seuls bougent quelques relevés en petits fonds (au centième) et l'arrêt E-Flexer (3,14 → 3,16 L). Cela vient des changements de physique non commités d'autres agents (`helices.py`, `petits_fonds.py`), pas du banc.
   - Rapports et graphiques laissés dans `%TEMP%\banc_apres\` pour relecture.
7. **Non-conformité à trancher par ETDEL** : E4-10, butée avant → butée arrière non atteinte.
   - Cause apparente : la régulation de charge du § 5.4, avec `fraction_puissance_arriere` = 1,0, borne le pas en arrière dès que le navire ralentit. C'est la même borne que les ±0,656 au point fixe.
   - En navire libre, le critère « 28,5 s de +P_D_max à −P_D_max » du § 5.13 ne peut donc pas être tenu avec le limiteur du § 5.4. Les deux consignes se contredisent.
   - À décider : mesurer le temps jusqu'au pas ordonné tant que le limiteur ne borne pas, ou revoir la régulation de charge en arrière en mode manœuvre. Rien de touché.
8. **Vérification** :
   - `pytest tests -q -m "not lent"` : 2 268 réussis, 4 échecs attendus, 1 échec hors de mon périmètre (`tests/noyau/test_protocole.py::test_constantes_communes_identiques`, ACTIONS_CONFIGURATEUR, `protocole.py` modifié dans l'arbre par un autre chantier).
   - Tests du banc : 8 réussis.
   - Bancs : complet KVLCC2 (code 0) et E-Flexer (1 NON CONFORME), en parallèle ; `--essais spirale` sur les 14 autres navires joués, tous conformes ou relevés.
9. **Hors de mon périmètre** :
   - agent principal : § 5.13, rayer « à ajouter » pour les spirales et décrire le groupe ; À faire 0.26.0 (E4-10, spirales) ; trancher la contradiction du point 7 ; ajouter « spirale » à la liste des groupes de `--essais` au § 5.13 ;
   - `tests/` est ignoré par git (`.gitignore`), donc le test du banc n'est pas versionné, comme les autres.
10. **Doutes** :
    - seuil d'établissement et gains du pilote : ESTIME ;
    - la résolution de la largeur directe est de 0,5° ;
    - la décharge normale de l'essai des modes reste à 24 nœuds imposés (non demandé par la tâche).

Références — documents utilisés :
- OMI, MSC/Circ.1053 (16/12/2002), Explanatory notes to the standards for ship manoeuvrability, annexe § 1.2.2.7 et appendice 4 (§ 1, 2.1, 2.2, 2.3.1) : https://www.traficom.fi/files/media/regulation/22701-MSC_1-Circ_1053_-_tulkinta_ship_manoeuvrability.pdf
- OMI, résolution MSC.137(76), Standards for ship manoeuvrability (citée par la Circ.1053, texte non lu au paragraphe près).
- `docs/10_physique.md` § 5.4 et § 5.13 ; `.claude/taches/brief_corrections.md` ; journaux `survitesse_regulateur.md` et `retour_pas_manoeuvre.md`.

Documents utiles :
- ISO 13643-3:2017, Manoeuvring of ships — Part 3 : yaw stability and steering (§ 7 et 8, spirales).
- IACS UR M3 (régulation de régime).
