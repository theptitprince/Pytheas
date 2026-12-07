<!-- ETDEL © 2026 — compte rendu : programme de charge MaK du mode combiné des quatre-temps et retenue du levier (agent propulsion) -->
# Quatre-temps, mode combiné : programme de charge MaK appliqué (23/11/2026). Copie `chantiers\quatre_temps_mak`, rien de commité.
- **Fiches** : `navires/ferry_eflexer/navire.toml` l. 264-286 (commentaires et sources) : `programme_charge_fractions = [0.10, 0.50, 1.0]` (0,50 `# ESTIME`, ± 5 %), `programme_charge_durees_s = [50.0, 180.0]`, `pente_charge_urgence_s = 0.018`, `duree_decharge_min_s = 30.0`, source MaK VM 43 C Propulsion 08.2012 § 2.4. Mêmes valeurs dans `ferry_barfleur`, `ferry_pride_of_kent`, `roulier_coraggio` (l. 110-114) et `ferry_cote_d_opale` (l. 97-101), avec un commentaire en bout de ligne : ce sont des sorties d'`estimer_navire` (copie de l'E-Flexer), une régénération redonne les mêmes valeurs. Aucun coefficient publié touché.
- **Code** `pytheas/serveur/physique/machine.py` (+51 lignes, sans nouvel état) : en-tête l. 106-109 ; constantes ESTIME l. 349-359 (`MARGE_RETENUE_REGIME` 0,005, `BANDE_RETENUE_PAS` 0,02, `BANDE_RETENUE_PUISSANCE` 0,02) ; `pas_combinateur_retenu` l. 919-931 ; `derivees` l. 1035-1055 et 1067.
  - Mode combiné, hors urgence, le load control retient le levier : le pas visé reste sous le pas du combinateur au régime de consigne, et la consigne de régime attend le pas.
  - La retenue lâche quand la capacité de la régulation de charge (couple du limiteur, sans le terme de retard) passe sous l'enveloppe. Les deux poids varient linéairement sur leur bande, sans bascule : une première version à bascule faisait cycler le pas au point fixe (± 0,025, période 11 s), corrigé.
  - Mode manœuvre, urgence et `loi_inversion` inchangés ; états établis inchangés.
- **Relevé E-Flexer avant → après** (`tests\releve_quatre_temps.py` ; sorties `tests\avant_134.md`, `avant_2.md`, `fiches_13.md` (fiches seules), `apres_1342.md`) :
  - Navire tenu à l'arrêt, 95 % de la poussée : Stop → En avant toute 369 → 182 s ; En arrière toute 187 → 118 s ; Stop → Demi 15,7 → 24,0 s (23,0 avec les seules fiches, car la loi MaK monte à 0,8 %/s sous 50 % contre 1,1 ; le code ajoute 1 s) ; crans plus bas inchangés.
  - Navire tenu en route : Demi → En avant toute 392 → 176 s ; arrêt, En arrière toute → En avant toute 265 → 135 s. Les baisses et Demi → Demi en arrière (19 → 37 s) ralentissent avec la décharge de 30 s.
  - Coup de fouet navire libre, Stop → En avant toute :
    - pas de 0,312 à 5 s, 0,575 à 10 s, 0,669 à 15 s et 0,688 à 20 s (avant : 0,40 à 10 s, puis 0,28 à 15 s) ;
    - poussée à 15 s : 918 → 1 248 kN, égale à celle de Stop → Demi ;
    - baisses cumulées du pas : 0,0035 en 30 s, 0,0046 en 300 s ;
    - pas du levier (0,958) atteint vers 290 s (avant : 0,895 à 300 s) ;
    - vitesse à 60, 120 et 300 s : 5,8 / 12,0 / 21,9 nœuds (avant : 6,1 / 12,2 / 20,7).
  - Point fixe, navire tenu : le pas monte à 0,750 (85 s), puis descend sans à-coup à 0,656 pendant que le régime monte sous le limiteur de couple (baisses cumulées 0,097 pour une descente nette de 0,094) ; pleine charge à 210 s.
  - Les quatre autres navires : 95 % de la poussée d'En avant toute en 182 à 186 s (avant : 362 à 369 s).
- **Tests** (copie, non suivis) :
  - `tests\propulsion\test_charge_mak.py`, nouveau : loi lue pour les cinq navires ; pas sans recul et poussée au moins égale à celle de Demi sur un coup de fouet **navire tenu** (le cas libre n'est couvert que par le relevé) ; essai `lent` de pleine charge au point fixe, sans blocage.
  - `test_machine.py` : décharge de 15 → 30 s et deux docstrings, **à reporter dans `Pytheas\tests` à la fusion**.
  - Résultats : propulsion entière, essais lents compris, 337 réussis ; banc `-m "not lent"` 24 réussis ; `test_empreintes.py` entier (19 campagnes J1 et § 5.9) 20 réussis, identiques au bit près.
- **Choix faits** :
  - Descente normale MaK de 30 s appliquée à la course du pas (décharge), retour de l'arrière vers le pas nul compris.
  - Descente d'urgence MaK de 10 s non appliquée : la vitesse du servomoteur la borne (environ 14 s).
  - Retenue en marche avant seulement : en arrière toute, le régime monte encore à pas constant.
  - Pente de régime de 2 %/s inchangée.
- **Hors de mon périmètre** : `banc_essais/references.py` l. 566, `E4_10_DECHARGE_MIN_S` = 15 s (critère « ≥ », toujours tenu) : à porter à 30 s par `validation`. À reporter par le principal dans `docs/10_physique.md` : § 5.4 l. 184 (décharge de 30 s, retenue du levier), « À faire » l. 608 (loi codée), référence MaK 08.2012 l. 668.
- **Non vérifié** : banc complet (E4-10 et suivants), lancement réel, suites de tests hors propulsion et banc.

Références — utilisés : Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4 ; journaux `mak_courbe_charge.md`, `quatre_temps_releve.md` ; `docs/10_physique.md` § 5.4. Utiles : journaux `deux_temps_constructeur.md`, `deux_temps_validation.md`.
