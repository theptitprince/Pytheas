<!-- ETDEL © 2026 — compte rendu : quatre-temps, départ de l'enveloppe de charge à l'ordre (tâche quatre_temps_palier, partie a, agent propulsion) -->
# Quatre-temps : l'enveloppe de charge part de la charge réelle (27/11/2026)

Copie `chantiers\palier`, branche `chantier/palier`, commit **3b25004** (machine.py seul, sans push, versions intactes).

## Cause (mesurée)
Le script de mesure fait un Stop établi en mode combiné, puis un ordre (E-Flexer, vitesse tenue). Il relève au Stop une charge réelle de 0,0854 et une enveloppe `charge_admise_0` de 0,2654.

La loi de l'enveloppe était `dL/dt = pente(L) − max(L − charge − marge, 0)/tau_charge`. Le programme montait sans arrêt, même sans demande, et la descente vers charge + marge le compensait. L'enveloppe se posait donc sur le point fixe **charge + marge + pente·tau_charge** = 0,0854 + 0,10 + 0,008 × 10 = 0,2654, la valeur relevée au chiffre près.

Les 0,18 de trop se décomposent ainsi :
- la marge de charge : 0,10 ;
- le terme pente × tau_charge : 0,08.

## Correctif
Fichier : `pytheas/serveur/physique/machine.py`, `MachinePasVariableDynamique.derivees`, lignes 1085-1092 ; en-tête du module, lignes 104-106.

- **Poids de demande.** Un poids `demande` dans [0, 1] est lu sur le levier, et non sur la consigne bornée :
  - l'écart vaut max(|pas du levier| − |pas réel|, (régime visé − consigne)/régime nominal) ;
  - le poids varie linéairement sur `BANDE_RETENUE_PAS` (0,02), sans bascule ;
  - en urgence, il vaut 1.
- **Loi de l'enveloppe.** `dL = demande·[loi d'avant] + (1 − demande)·(charge − L)/tau_charge`.
  - Avec demande = 1, la loi d'avant s'applique telle quelle : pente MaK, marge et descente.
  - Sans demande, l'enveloppe revient à la charge réelle, en tau_charge, dans les deux sens. L'ordre suivant part de là.
- **Ce qui ne change pas :**
  - état dans `EtatNavire` (actionneur `charge_admise_<i>`), fonction pure, aucun nouvel état ;
  - aucun coefficient publié, aucune fiche modifiée ;
  - pente MaK inchangée ;
  - mode manœuvre non touché (branche à part).

## Temps de l'ordre à 50 % de puissance réelle
Conditions : Stop établi en combiné, ordre levier +1, vitesse tenue, ligne 0. Le temps est celui de la première puissance ≥ 0,50 de la puissance maximale. Il est rendu tel qu'il sort, sans réglage.

| Navire | Charge au Stop | Enveloppe au Stop, avant → après | t50 avant | t50 après |
|---|---|---|---|---|
| ferry_barfleur | 0,0687 | 0,2487 → 0,0687 | 34,94 s | 54,22 s |
| ferry_cote_d_opale | 0,0854 | 0,2654 → 0,0854 | 32,90 s | 52,16 s |
| ferry_eflexer | 0,0854 | 0,2654 → 0,0854 | 32,90 s | 52,16 s |
| ferry_pride_of_kent | 0,0643 | 0,2443 → 0,0643 | 35,54 s | 54,78 s |
| roulier_coraggio | 0,0779 | 0,2579 → 0,0779 | 33,42 s | 53,08 s |

Après correction, t50 ≈ (0,50 − charge au Stop)/0,008 + 0,3 s. Le programme démarre à la charge réelle et non plus à 0,10 (premier point de la fiche). C'est pourquoi le temps dépasse 50 s de 2 à 5 s.

## Inchangé : preuve par le même script
Méthode : empreintes SHA-256 de tous les actionneurs, pas à pas, avant → après.

| Cas | Empreinte avant | Empreinte après | Verdict |
|---|---|---|---|
| Mode manœuvre, E-Flexer, Stop → +1, 60 s | f672885657619bf5 | f672885657619bf5 | identique au bit près |
| Deux-temps, KVLCC2, régime 0 → 1 tr/s, 60 s | d8285553e307b110 | d8285553e307b110 | identique au bit près |
| Loi d'inversion, ferry d'Hiroshima, 30 s | c1fbfb0a596bb788 | c1fbfb0a596bb788 | identique au bit près |
| Urgence, E-Flexer combiné, +1 établi → −1, 60 s | 22d19758559e64fc | 94824e7f78146e2e | différente, écart non physique (ci-dessous) |

Détail de l'urgence :
- **État de départ.** Il diffère de 1e-6 : l'établissement converge par un autre chemin, l'enveloppe étant au-dessus de son plafond de 1,0.
- **Même état de départ au bit près** (sauvé depuis le code d'avant) :
  - écart maximal de puissance : 3,8e-6 en relatif ; de poussée : 2,5e-6 en relatif ;
  - écart de pas : 1,5e-6 ; de régime : 9e-7 tr/s ; d'enveloppe : 1,6e-4.
- **Origine.** Le seul écart vient du tout premier pas de 20 ms. L'état discret « urgence » n'est posé qu'en fin de pas (ordre de `maj_discrete`, existant). Pendant ce pas, la demande est nulle : en marche arrière, le pas du levier (0,62) est sous le pas réel (0,656).
- **Verdict.** La course d'urgence est inchangée au millionième près.

Autres contrôles :
- **Question 7** (manœuvre établi à Demi, puis combiné sans toucher au levier) : puissance 0,5330 → 0,4658, pas final 0,7104, identiques avant et après. La puissance ne descend jamais sous sa valeur établie en combiné.
- **Stop → Demi en combiné** (fin de rampe) :
  - avant : une inversion du pas, baisses cumulées de 0,00158 ;
  - après : aucune inversion, aucune baisse ;
  - même état final.

## Tests
- `tests\propulsion\test_enveloppe_depart.py` (nouveau, non versionné) : E-Flexer et Pride of Kent, trois contrôles :
  - enveloppe au Stop égale à la charge réelle (à 1e-3 près) ;
  - après l'ordre, enveloppe ≤ charge au Stop + pente·t ;
  - t50 ≥ (0,50 − charge au Stop)/pente.
- `tests\propulsion\test_charge_mak.py::test_coup_de_fouet_sans_recul_du_pas` : le seuil du pas à 15 s passe de > 0,6 à > 0,4, avec un commentaire. Le pas vaut 0,455 à 15 s. La valeur 0,6 avait été relevée avec l'enveloppe en avance de 0,18 : c'est une conséquence attendue du correctif, pas une régression. Les deux autres contrôles du test (pas sans recul, poussée ≥ Demi) sont inchangés et passent.
- `tests\` est copié de `Pytheas\tests` dans la copie (absent avant, non versionné).
- **`pytest -m "not lent"`** (sortie lue en entier) : **2454 réussis, 81 sautés, 179 désélectionnés, 3 xfail, 0 échec** (266,7 s).
- **Essai lent `test_pleine_charge_au_point_fixe_sans_verrouillage`**, lancé seul : réussi (pleine charge et pas de 0,656 en moins de 240 s).

## Conséquences et points pour l'agent principal
- **États établis en combiné.** L'enveloppe repose désormais sur la charge réelle, et non plus 0,18 au-dessus. Toute montée d'allure en combiné (Demi → Toute, etc.) part de la charge du moment, au programme MaK. Toutes les prises de charge du combiné sont donc plus lentes qu'avant : relevés de `quatre_temps_mak.md` et E4-10 à repasser par `validation`.
- **Marge de charge.** `marge_charge` ne joue plus au repos en combiné ; elle ne compte que pendant une demande, et en mode manœuvre.
- **À reprendre par le principal** :
  - commentaire de la fiche E-Flexer, l. 278-283 : « Départ 0,10 (marge de charge) », « Enveloppe … au-dessus de la charge réelle : marge de 10 % » ;
  - `docs/10_physique.md` § 5.4 (loi de charge) ;
  - question ouverte 9 : cause établie, corrigée ; t50 de 52 à 55 s.
- **Non vérifié** : banc complet (non lancé, selon la consigne), rejeu d'une session d'avant, lancement réel.

## Références
Documents utilisés :
- `.claude/taches/quatre_temps_palier.md` ;
- `docs/10_physique.md` § 5.4 et questions ouvertes 7, 9 et 10 ;
- journal `.claude/taches/journal/quatre_temps_mak.md` ;
- Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4 ;
- `navires/ferry_eflexer/navire.toml` l. 264-288.

Documents utiles :
- `docs/00_cadre.md` § 4.5 et 4.8 ;
- journal `.claude/taches/journal/mak_relecture.md` ;
- futur journal `quatre_temps_palier_b.md` (critère E4-18, agent validation).
